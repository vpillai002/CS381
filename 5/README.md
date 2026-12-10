# CS381 Project 5

This project implements a small convolutional neural network for recognizing handwritten digits from MNIST-style 28×28 grayscale images.

## Project goal

The network is intended to:

1. Apply 20 learned 9×9 filters to each 28×28 image.
2. Produce 20 feature maps of size 20×20.
3. Flatten the feature maps into 8,000 values.
4. Pass those values through a hidden layer with `k` neurons.
5. Produce 10 output values, one for each digit from 0 through 9.
6. Use softmax, minibatch training, shuffled examples, epoch evaluation, and confusion-matrix reporting.

The implementation is being developed incrementally. The current code includes convolution, application of all 20 filters, filter loading, and training-data loading. The neural-network training portion is still to be implemented.

## Directory contents

```text
project5.py
cs381-project5-data-files/
├── train0.csv ... train9.csv
├── valid0.csv ... valid9.csv
└── filters.txt
```

Each training CSV contains 1,000 examples, and each validation CSV contains 250 examples. Each row contains 785 comma-separated values:

- The first value is the digit label.
- The remaining 784 values are the 28×28 image pixels.

The files are separated by digit, so `train3.csv` and `valid3.csv` contain examples of digit `3`.

`filters.txt` contains the supplied 20 filters, each with shape 9×9. The file includes `# New slice` comment lines and is loaded by `load_filters()`.

## Functions

1. `apply_filter(image, filter_)`

- Applies one 9 X 9 filter to a 28 X 28 image. It slides across the image and produces one 20 X 20 feature map.

2. `apply_all_filters(image, filters)`

- Applies all 20 filters to one image by repeatedly calling apply_filter()

Output shape:

```text
(20, 20, 20)
```

3. `load_filters(file_path)`

- Loads the supplied values from filters.txt, reshapes them, and returns:

```text
(20, 9, 9)
```

4. `load_digit_file(file_path)`

- Loads one CSV file, separates the label column from the 784 pixel values, and reshapes the pixels into 28 x 28 images.

For `train0.csv`:

```text
images: (1000, 28, 28)
labels: (1000,)
```

5. `load_dataset(data_directory, split)`

- Loads all ten files for a split, such as `train0.csv` through `train9.csv`, and combines them into one dataset.

Training output:

```text
images: (10000, 28, 28)
labels: (10000,)
```

If can also be used for the validation files with:

```python
load_dataset(data_directory, "valid")
```

6. `flatten_feature_maps(feature_maps)`

- Converts one image's feature maps from:

```text
(20, 20, 20)
```

into:

```text
(8000,)
```

7. `main()`

Runs the current tests and demonstrations: creates the synthetic image, applies filters, loads the supplied filters, and load the data.

8. `relu(values)`

- Applies the ReLU activation function. Negative values become zero, while positive values remain unchanged.

9 `hidden_layer(inputs, weights, biases)`

- Computes the hidden layer values by multiplying the flattened feature vector by the hidden-layer weights, adding the biases, and applying ReLU. The hidden layer contains `k` neurons.

10. `output_layer(hidden_values, weights, biases)`

- Computes the 10 output logits by multiplying the hidden-layer values by the output weights and adding the output biases. Each output corresponds to one digit from 0 through 9. Softmax will convert these logits into probabilities.

11. `softmax(logits)`

Converts the ten output logits into probabilities. The probabilities add up to 1, and the largest probability represents the network's predicted digit.

12. `cross_entropy_loss(probabilities, label)`

- Measures how incorrect a prediction is. The loss is small when the correct digit has a high probability and large when the correct digit has a low probability.

13. 

- `update_output_layer(hidden_values, probabilities, label, output_weights, output_biases, learning_rate)`

  Updates the output-layer weights and biases after one prediction. It compares the predicted probabilities with the correct label, calculates the output-layer gradients, and adjusts the parameters using the learning rate.

  14. `update_hidden_layer(...)`

  -Sends the output error backward through the output weights, applies the ReLU rule, and updates the hidden-layer weights and biases.

15. `shuffle_data(images, labels, rng)`

- Randomly reorders the images and labels using the same permutation so that each image remains matched with its label.

16. `create_minibatches(images, labels, batch_size)`

- Produces smaller groups of images and labels for minibatch processing without loading duplicate copies into memory.

17. `forward_pass(...)`

- Runs one image through the convolutional filters, flattening step, hidden layer, output layer, and softmax. It returns the intermediate values needed for loss calculation and training.

18. `update_hidden_layer(...)`

- Sends the prediction error backward through the output layer and updates the hidden-layer weights and biases.

19. `train_one_batch(...)`

- Processes one minibatch, averages the gradients from its images, and updates the hidden and output layers once.

20. `shuffle_data(images, labels, rng)`

- Randomly reorders the images and labels using the same permutation so that each image stays paired with its label.

21. `create_minibatches(images, labels, batch_size)`

- Divides the shuffled data into smaller groups for minibatch training.

22. `train_one_epoch(...)`

- Shuffles the training data, divides it into minibatches, trains on each minibatch, and returns the average loss for the epoch. It has currently been tested on a small subset of the training data.

23. `train_one_epoch(...)`

- Shuffles the training data, divides it into minibatches, trains on every minibatch, and returns the average training loss for the epoch.

24. `evaluate_model(...)`

- Runs the trained model on a dataset without updating any weights. It returns the average loss and classification accuracy.

## The Major Pipeline So Far:

```text
CSV files
   ↓
Load images and labels
   ↓
Combine digit files
   ↓
Shuffle training data
   ↓
Create minibatches
   ↓
For one image:
    28×28 image
       ↓
    20 convolution filters
       ↓
    20×20×20 feature maps
       ↓
    flatten to 8,000 values
       ↓
    hidden layer with k neurons
       ↓
    ReLU activation
       ↓
    10 output logits
       ↓
    softmax probabilities
       ↓
    cross-entropy loss
       ↓
    update output and hidden weights
```


## Requirements

- Python 3
- NumPy

## Create and activate the virtual environment

From this Project 5 directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy
```

If NumPy is not installed on your local machine, the virtual environment must be activated before running the project. An activated environment is indicated by `(.venv)` in the terminal prompt.

To leave the environment:

```bash
deactivate
```

## Run the project

From this directory, with the virtual environment activated:

```bash
python project5.py
```

The current version runs dimension checks using a synthetic 28×28 image, loads the filters, and loads the combined training data. It should report shapes including:

```text
Image shape: (28, 28)
Filter shape: (20, 9, 9)
Feature map shape: (20, 20)
Feature maps shape: (20, 20, 20)
Loaded filters shape: (20, 9, 9)
Training images shape: (10000, 28, 28)
Training labels shape: (10000,)
```

## Development status

- [x] Set up the Python entry point
- [x] Represent 28×28 images and 9×9 filters with NumPy
- [x] Apply one filter without padding
- [x] Apply all 20 filters
- [x] Load the supplied filters
- [x] Load individual digit CSV files
- [x] Combine the ten training files into one training set
- [x] Load and combine the validation files
- [x] Flatten feature maps
- [x] Implement the hidden layer and output layer
- [x] Implement softmax and loss calculation
- [x] Implement forward propagation
- [x] Implement hidden and output layer updates
- [x] Shuffle training data
- [x] Create minibatches
- [x] Train on one minibatch
- [x] Test the epoch-training loop on a small subset
- [X] Train for a full epoch using all training data
- [X] Evaluate the validation set
- [ ] Add confusion-matrix reporting

### Current result

After one full training epoch:

- Training loss: approximately 0.963
- Validation loss: approximately 0.480
- Validation accuracy: approximately 87.2%
- Runtime: approximately 2 minutes 17 seconds on the local machine