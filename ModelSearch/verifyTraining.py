import os
import config

def needs_restart():
    if os.path.exists(config.checkpoint['nnCheckpointFile']):
        return True
    else:
        return False
