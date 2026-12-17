import config

def save_current_step(generation, step_id):
    """Saves the current generation and step ID to a checkpoint file."""
    try:
        with open(config.checkpoint['gaLoopCheckpointFile'], 'w') as f:
            # Format: 'generation,step_id'
            f.write(f"{generation},{step_id}\n")
    except IOError as e:
        print(f"Error writing checkpoint file: {e}")
        # Consider logging this critical error

def load_current_step(current_generation):
    """
    Loads the last saved step ID. 
    Returns 0 if the checkpoint is missing or belongs to an older generation.
    """
    try:
        with open(config.checkpoint['gaLoopCheckpointFile'], 'r') as f:
            data = f.read().strip()
            if not data:
                return 0 # File empty

            try:
                gen, step = map(int, data.split(','))
            except ValueError:
                print("Checkpoint file format error, resuming from step 0.")
                return 0
            
            if gen < current_generation:
                # Started a new generation without finishing the previous one's steps
                return 0
            elif gen == current_generation:
                # Resuming within the current generation
                return step
            else:
                # Should not happen if nnEncoding.get_current_generation() is correct
                print(f"Checkpoint generation ({gen}) is ahead of actual generation ({current_generation}). Resuming from step 0.")
                return 0

    except FileNotFoundError:
        # No checkpoint found, start at step 0
        return 0
    

### utility functions for NN checkpoint
def save_nn_checkpoint(generation, network_index):
    """Saves the current generation and the index of the last processed network."""
    try:
        with open(config.checkpoint['nnCheckpointFile'], 'w') as f:
            # Format: 'generation,network_index'
            f.write(f"{generation},{network_index}\n")
    except IOError as e:
        print(f"### WARNING: Error writing NN checkpoint file: {e}")

def load_nn_checkpoint(current_generation):
    """
    Loads the last saved network index.
    Returns 0 if the checkpoint is missing or belongs to an older generation.
    """
    try:
        with open(config.checkpoint['nnCheckpointFile'], 'r') as f:
            data = f.read().strip()
            if not data:
                return 0 # File empty

            try:
                gen, index = map(int, data.split(','))
            except ValueError:
                print("### WARNING: NN Checkpoint file format error, resuming from network 0.")
                return 0
            
            if gen < current_generation:
                # New generation, start from the first network
                return 0
            elif gen == current_generation:
                # Resuming within the current generation, start from the recorded index
                return index
            else:
                # Generation is ahead (should not happen), fall back
                print(f"### WARNING: Checkpoint gen ({gen}) > actual gen ({current_generation}). Resuming from network 0.")
                return 0

    except FileNotFoundError:
        # No checkpoint found, start at network index 0
        return 0
    
def delNnCheckpointFile():
    """Deletes the NN checkpoint file if it exists."""
    import os
    try:
        if os.path.exists(config.checkpoint['nnCheckpointFile']):
            os.remove(config.checkpoint['nnCheckpointFile'])
    except Exception as e:
        print(f"### WARNING: Error deleting NN checkpoint file: {e}")
### End of utility functions for NN training

