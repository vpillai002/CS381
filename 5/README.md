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
- [ ] Load and combine the validation files
- [ ] Flatten feature maps
- [ ] Implement the hidden layer and output layer
- [ ] Implement softmax and training updates
- [ ] Add minibatch training and shuffling
- [ ] Add epoch evaluation and confusion-matrix reporting
