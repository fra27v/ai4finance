import config
import numpy as np
# Make numpy values easier to read.
np.set_printoptions(precision=3, suppress=True)
import tensorflow as tf
from keras import Model,regularizers
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras import mixed_precision
policy = mixed_precision.Policy('mixed_float16')
mixed_precision.set_global_policy(policy)

def nnTrain(dir,id,expert_ds,val_dataset,aLayers,attention):
	"""Trains a neural network with multi-head attention and saves it."""

    # Get the input shape from the dataset
	input_shape = expert_ds.element_spec[0].shape[1:]

	# Define input layer
	input_layer = tf.keras.layers.Input(shape=input_shape)
	F=input_shape[0]


	# Add dense layers dynamically
	x = input_layer

	#in case of self-attention, create tokens and apply self-attention
	#then overwrite x with the attention output
	if attention==config.attentionTypes['SelfAttention']:
		# Create "tokens": (batch, F, 1)
		tokens = tf.keras.layers.Reshape((F, 1))(input_layer)
		# Per-feature embedding without mixing features (1x1 conv == TimeDistributed(Dense))
		tokens = tf.keras.layers.Conv1D(filters=32, kernel_size=1, activation="relu")(tokens)  # (batch, F, 32)
		# True self-attention over features; softmax over F now makes sense
		attn = tf.keras.layers.Attention()([tokens, tokens]) # (batch, F, 32)
		attn = tf.keras.layers.SpatialDropout1D(0.5)(attn)
		x = tf.keras.layers.Flatten()(attn)  

	for units in aLayers:
		#Source: L1 / L2 regularization: https://keras.io/api/layers/regularizers/
		x = tf.keras.layers.Dense(units, kernel_regularizer=regularizers.l1_l2(l1=1e-5, l2=1e-4))(x)
		#for activation see https://keras.io/api/layers/activations/
		x = tf.keras.layers.LeakyReLU()(x) # LeakyRelu Activation
		#Source: Dropout: https://keras.io/api/layers/regularization_layers/dropout/
		x = tf.keras.layers.Dropout(0.3)(x)  # Dropout after each dense layer
	
	if(attention==config.attentionTypes['MultiHeadAttention']):
		#Add attention layer
		# Reshape for Attention (batch, sequence_length=1, features)
		x_reshaped = tf.keras.layers.Reshape((1, x.shape[-1]))(x)
		attention_output = tf.keras.layers.MultiHeadAttention(num_heads=4, key_dim=16, kernel_regularizer=regularizers.l2(1e-4))(x_reshaped, x_reshaped, x_reshaped)
		attention_output = tf.keras.layers.SpatialDropout1D(0.5)(attention_output)
		# Flatten back to 2D
		x = tf.keras.layers.Flatten()(attention_output)
	
	# Output layer
	output_layer = tf.keras.layers.Dense(1, activation='sigmoid')(x)
	
	model = Model(inputs=input_layer, outputs=output_layer)
	metrics=[
		tf.keras.metrics.BinaryAccuracy(name='binary_accuracy'),
		tf.keras.metrics.AUC(name="auc")
	]
	optimizer = tf.keras.mixed_precision.LossScaleOptimizer(tf.optimizers.Adam(), dynamic=True)
	model.compile(loss = 'binary_crossentropy',optimizer = optimizer, metrics=metrics)

	# **Early Stopping to Prevent Overfitting**
	early_stopping = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True, mode='min')

	#Train the model
	model.fit(
		expert_ds,
		validation_data=val_dataset,
		verbose=0, 
		epochs=30, 
		callbacks=[early_stopping]
	)
	model.save(f"{dir}/{id}.keras")
	return(model)




