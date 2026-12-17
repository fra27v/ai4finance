import os
# ---- Env: CPU only + disable aggressive libs + single-thread everywhere ----
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "1"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"   # disable oneDNN paths

# BLAS/OpenMP controls (helps on Windows)
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("KMP_AFFINITY", "noverbose,granularity=fine,compact,1,0")
os.environ.setdefault("KMP_BLOCKTIME", "0")

# TF threading (env + programmatic)
os.environ.setdefault("TF_NUM_INTRAOP_THREADS", "1")
os.environ.setdefault("TF_NUM_INTEROP_THREADS", "1")

# Make hashing deterministic (avoid odd graph keys under concurrency)
os.environ.setdefault("PYTHONHASHSEED", "0")

import zmq, numpy as np, config, re, traceback, sys, signal, faulthandler, tensorflow as tf
from keras import models
import atexit, logging, gc

# Programmatic TF threading and device selection
try:
    tf.config.set_visible_devices([], "GPU")  # belt-and-suspenders with CUDA_VISIBLE_DEVICES=-1
except Exception:
    pass
try:
    tf.config.threading.set_intra_op_parallelism_threads(1)
    tf.config.threading.set_inter_op_parallelism_threads(1)
except Exception:
    pass

# Optional: reduce TF noise
tf.get_logger().setLevel("INFO")

faulthandler.enable()
np.seterr(all="raise")

sAgentId, sNetId = sys.argv[1], sys.argv[2]
agentId = int(sAgentId)
verbose = False

minMessagesForTrace = 100


# ---------- logging (same as before) ----------
log_dir = config.paths['zmqAgentsLogDir']
log_file = os.path.join(log_dir, f"Agent{sAgentId}-{sNetId}.log")
logger = logging.getLogger(f"Agent{sAgentId}-{sNetId}")
logger.setLevel(logging.ERROR)
fh = logging.FileHandler(log_file, encoding="utf-8")
fh.setFormatter(logging.Formatter(
    f"[Agent{sAgentId}-{sNetId} %(asctime)s] %(levelname)-8s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
))
logger.addHandler(fh)
logger.info(f"ZMQ Server starting (PID {os.getpid()}) for agent {sAgentId}, network {sNetId}")

# ---------- exit handlers ----------
def handle_exit(signum=None, frame=None):
    logger.info(f"Process {os.getpid()} exiting due to signal {signum}")
    sys.exit(0)
for sig in (signal.SIGINT, signal.SIGTERM):
    try: signal.signal(sig, handle_exit)
    except Exception as e: logger.error(f"Failed to register signal {sig}: {e}")
atexit.register(lambda: logger.info(f"Process {os.getpid()} exiting via atexit"))

# ---------- safe predict function ----------
def make_predict_fn(model):
    # Ensure inference-only, float32
    model.trainable = False

    @tf.function(autograph=False, jit_compile=False, reduce_retracing=True)
    def _predict(x):
        return model(x, training=False)

    # Warm up once to lock shape/dtypes
    try:
        exp = int(model.input_shape[1])
        with tf.device("/CPU:0"):
            _ = _predict(tf.zeros((1, exp), dtype=tf.float32))
    except Exception as e:
        logger.warning(f"Warmup failed: {e}")
    return _predict

# ---------- load model ----------
networks = {}
netFilename = f"{sNetId}.keras"
if not os.path.isfile(netFilename):
    logger.error(f"Network file not found: {netFilename}")
    sys.exit(1)

try:
    model = models.load_model(netFilename, compile=False)
    predict_fn = make_predict_fn(model)
    networks[sNetId] = (model, predict_fn)
    logger.info(f"Loaded network: {netFilename}")
except Exception as e:
    logger.error(f"Error loading model {netFilename}: {e}")
    sys.exit(1)

# ---------- ZMQ setup ----------
context = zmq.Context()
socket = context.socket(zmq.REP)
socket.setsockopt(zmq.LINGER, 0)
port = config.socket['testAgentBasePort'] + agentId
try:
    socket.bind(f"tcp://127.0.0.1:{port}")
except zmq.ZMQError as e:
    logger.error(f"Port {port} already in use: {e}")
    sys.exit(1)
logger.info(f"ZMQ server started on port {port} (PID {os.getpid()})")

def replySocket(msg, model, predict_fn, verbose):
    # Validate input length/dtype strictly
    try:
        expected = int(model.input_shape[1])
    except Exception:
        logger.error(f"Invalid input_shape: {getattr(model, 'input_shape', None)}")
        return "-1"

    parts = msg.split(',')
    if len(parts) != expected:
        logger.warning(f"Expected {expected} features, got {len(parts)} -> {msg}")
        return "-1"

    try:
        arr = np.asarray(parts, dtype=np.float32).reshape(1, expected)  # contiguous float32
        if not np.isfinite(arr).all():
            logger.warning(f"Non-finite input: {arr}")
            return "-1"
    except Exception as e:
        logger.error(f"Float parse failed: {e}")
        return "-1"

    try:
        with tf.device("/CPU:0"):
            y = predict_fn(tf.convert_to_tensor(arr, dtype=tf.float32))
            pred = float(np.ravel(y.numpy())[0])
        return str(pred)
    except Exception as e:
        logger.error("Model inference failed: %s\n%s", e, traceback.format_exc())
        # Give TF a chance to clean up any bad kernel state
        try:
            gc.collect()
        except Exception:
            pass
        return "-1"

# ---------- main loop ----------
keepActive = True
countMessages = True
messagesReceived = 0
try:
    while keepActive:
        try:
            message = socket.recv()
            if countMessages:
                messagesReceived += 1
                if messagesReceived > minMessagesForTrace:
                    countMessages = False
        except Exception as e:
            logger.warning(f"recv error: {e}\n{traceback.format_exc()}")
            continue

        try:
            decoded = message.decode("utf-8")
            logger.debug(f"Received message: {decoded}")
        except Exception:
            socket.send(b"-1")
            continue

        if decoded == "STOP":
            logger.info("Received STOP command")
            keepActive = False
            socket.send(b"-1")
            continue

        if decoded == "VERBOSITY":
            verbose = not verbose
            socket.send(b"1")
            continue

        m = re.search(r'([^,]+),.+', decoded)
        if not m:
            socket.send(b"-1")
            continue

        netId = m.group(1)
        if not re.fullmatch(r'\d+G\d+', netId):
            socket.send(b"-1")
            continue

        body = decoded.replace(netId + ",", "")
        if "nan" in body:
            socket.send(b"-1")
            continue

        try:
            model, predict_fn = networks[netId]
        except KeyError:
            logger.error(f"Network ID {netId} not loaded.")
            socket.send(b"-1")
            continue

        result = replySocket(body, model, predict_fn, verbose)
        try:
            logger.debug(f"Sending response: {result}")
            socket.send(result.encode("ascii"))
        except zmq.ZMQError:
            # client likely disappeared; move on
            pass
except Exception as e:
    logger.error(f"Main loop exception: {e}\n{traceback.format_exc()}")
finally:
    if messagesReceived < minMessagesForTrace:
        untestedFilename = f"untested.log"
        with open(untestedFilename, "a", buffering=1) as f:
            f.write(f"{sNetId}\n")
    logger.info("Shutting down ZMQ server...")
    socket.close()
    context.term()
    logger.info("ZMQ server closed successfully.")
