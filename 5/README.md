# CS381 Project 5

## Group Members

- Will Meyer
- Vishnu Pillai

This project implements a small convolutional neural network for recognizing handwritten digits from MNIST-style 28×28 grayscale images.

## Project goal

The network is intended to:

1. Apply 20 provided 9×9 filters to each 28×28 image.
2. Produce 20 feature maps of size 20×20.
3. Flatten the feature maps into 8,000 values.
4. Pass those values through a hidden layer with `k` neurons.
5. Produce 10 output values, one for each digit from 0 through 9.
6. Use softmax, minibatch training, shuffled examples, epoch evaluation, and confusion-matrix reporting.

The current code implements the CNN training and test-evaluation workflow described below.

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

### Data loading

- `load_digit_file(file_path)`

  Loads one CSV file and separates its labels from its 28×28 images.

- `load_dataset(data_directory, split)`

  Loads and combines the ten digit files for either the training set or the test set.

- `load_filters(file_path)`

  Loads the 20 provided 9×9 convolution filters.

### CNN and prediction

- `apply_filter(image, filter_)`

  Applies one 9×9 filter to a 28×28 image and produces a 20×20 feature map.

- `apply_all_filters(image, filters)`

  Applies all 20 filters and produces a 20×20×20 collection of feature maps.

- `relu(values)`

  Replaces negative values with zero.

- `flatten_feature_maps(feature_maps)`

  Converts the feature maps into an 8,000-value vector.

- `hidden_layer(inputs, weights, biases)`

  Computes the hidden-layer values and applies ReLU.

- `output_layer(hidden_values, weights, biases)`

  Computes the ten output logits.

- `softmax(logits)`

  Converts the ten logits into probabilities.

- `forward_pass(...)`

  Runs one image through convolution, ReLU, flattening, the fully connected layers, and softmax.

### Loss and batching

- `cross_entropy_loss(probabilities, label)`

  Measures how far the predicted probability distribution is from the correct label.

- `shuffle_data(images, labels, rng)`

  Randomly shuffles images and labels using the same permutation.

- `create_minibatches(images, labels, batch_size)`

  Divides the shuffled data into minibatches.

### Training

- `train_one_batch(...)`

  Computes averaged gradients for one minibatch and updates the fully connected weights.

- `train_one_epoch(...)`

  Shuffles the training data and trains on every minibatch for one epoch.

### Evaluation and program control

- `build_confusion_matrix(true_labels, predicted_labels)`

  Counts predictions by true digit and predicted digit.

- `evaluate_model(...)`

  Computes test loss, accuracy, predictions, and the confusion matrix without updating weights.

- `get_user_parameters()`

  Prompts the user for the number of epochs, hidden neurons, and minibatch size.

- `main()`

  Loads the data, initializes the model, trains for the requested epochs, evaluates the test set, and reports the required results.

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
   ReLU on feature maps
      ↓
   flatten to 8,000 values
      ↓
   hidden layer with k neurons
      ↓
   ReLU on hidden values
      ↓
   10 output logits
      ↓
   softmax probabilities
      ↓
   cross-entropy loss
      ↓
   update fully connected weights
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

The program reports the following:

- Training loss after each epoch
- Test loss, accuracy, and classification error after each epoch
- Lowest test error across all epochs
- Confusion matrix from the epoch with the lowest test error
- Total CPU time

From this directory, with the virtual environment activated:

```bash
python project5.py
```

The program prompts for:

```text
Enter number of epochs (e):
Enter hidden-layer size (k):
Enter minibatch size (m):
```

The project brief refers to these files as the test set. The supplied files are named `valid0.csv` through `valid9.csv`, so the program loads them as the test data.

The program loads the supplied filters and training/test data, trains the CNN for the requested number of epochs, and reports the lowest test error, the corresponding confusion matrix, and total CPU time.

## Development status

- [x] Set up the Python entry point
- [x] Represent 28×28 images and 9×9 filters with NumPy
- [x] Apply one filter without padding
- [x] Apply all 20 filters
- [x] Load the supplied filters
- [x] Load individual digit CSV files
- [x] Combine the ten training files into one training set
- [x] Load and combine the test files supplied as `valid*.csv`
- [x] Flatten feature maps
- [x] Implement the hidden layer and output layer
- [x] Implement softmax and loss calculation
- [x] Implement forward propagation
- [x] Implement hidden and output layer updates
- [x] Shuffle training data
- [x] Create minibatches
- [x] Train for a full epoch using all training data
- [x] Evaluate the test set after each epoch
- [x] Calculate classification error
- [x] Report the lowest test error
- [x] Add confusion-matrix reporting
- [x] Report total CPU time

### Example result

Results are from a run with 2 epochs, 50 hidden neurons, and minibatches of size 32.

The program produced:

```text
epochs: 2
hidden-layer size: 50
minibatch size: 32
```

The program produced:

```text
Lowest test error: 0.0984
Test accuracy at lowest error: 90.16%
CPU time: approximately 272 seconds
```

Results may vary depending on the selected parameters and the computer used to run the program.