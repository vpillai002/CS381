import numpy as np
from pathlib import Path
import argparse
import time

def apply_filter(image: np.ndarray, filter_: np.ndarray) -> np.ndarray:
    output = np.zeros((20,20))

    for row in range(20):
        for col in range(20):
            image_region = image[row:row + 9, col:col + 9]
            output[row, col] = np.sum(image_region * filter_)

    return output

def apply_all_filters(image: np.ndarray, filters: np.ndarray) -> np.ndarray: 
    
    feature_maps = np.zeros((20, 20, 20))

    for filter_index in range(20):
        feature_maps[filter_index] = apply_filter(image, filters[filter_index])

    return feature_maps

def load_filters(file_path: str) -> np.ndarray:
    filter_table = np.loadtxt(file_path, comments="#")
    filters = filter_table.reshape(9,9,20)
    filters = filters.transpose(2,0,1)
    return filters  

def load_digit_file(file_path: str) -> tuple[np.ndarray, np.ndarray]:
    data = np.loadtxt(
        file_path,
        delimiter=",",
        encoding="utf-8-sig"
    )

    labels = data[:, 0].astype(int)
    images = data[:, 1:].reshape(-1, 28, 28)

    return images, labels

def load_dataset(data_directory: str, split: str
) -> tuple[np.ndarray, np.ndarray]:
    all_images = []
    all_labels = []

    for digit in range(10):
        file_path = Path(data_directory) / f"{split}{digit}.csv"
        images, labels = load_digit_file(str(file_path))

        all_images.append(images)
        all_labels.append(labels)

    images = np.concatenate(all_images, axis=0)
    labels = np.concatenate(all_labels, axis=0)

    return images, labels

def flatten_feature_maps(feature_maps: np.ndarray) -> np.ndarray:
    return feature_maps.reshape(-1)  

def relu(values: np.ndarray) -> np.ndarray:
    return np.maximum(0, values)

def hidden_layer(
        inputs: np.ndarray,
        weights: np.ndarray,
        biases: np.ndarray
) -> np.ndarray:
    values = inputs @ weights + biases
    return relu(values)

def output_layer(hidden_values: np.ndarray,
                 weights: np.ndarray,
                 biases: np.ndarray
) -> np.ndarray:
    return hidden_values @ weights + biases

def softmax(logits: np.ndarray) -> np.ndarray:
    shifted_logits = logits - np.max(logits)
    exponentials = np.exp(shifted_logits)
    return exponentials / np.sum(exponentials)

def cross_entropy_loss(
        probabilities: np.ndarray,
        label: int
) -> float:
    probability = np.clip(
        probabilities[label],
        1e-12,
        1.0
    )

    return -np.log(probability)

def shuffle_data(
        images: np.ndarray,
        labels: np.ndarray,
        rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    permutation = rng.permutation(len(images))

    return images[permutation], labels[permutation]

def create_minibatches(
    images: np.ndarray,
    labels: np.ndarray,
    batch_size: int
):
    for start in range(0, len(images), batch_size):
        end = start + batch_size

        yield (
            images[start:end],
            labels[start:end]
        )

def forward_pass(
    image: np.ndarray,
    filters: np.ndarray,
    hidden_weights: np.ndarray,
    hidden_biases: np.ndarray,
    output_weights: np.ndarray,
    output_biases: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:

    image = image / 255.0

    feature_maps = apply_all_filters(image, filters)
    feature_maps = relu(feature_maps)
    flattened = flatten_feature_maps(feature_maps)

    hidden_values = hidden_layer(
        flattened,
        hidden_weights,
        hidden_biases
    )

    logits = output_layer(
        hidden_values,
        output_weights,
        output_biases
    )

    probabilities = softmax(logits)

    return flattened, hidden_values, probabilities

def train_one_batch(
    batch_images,
    batch_labels,
    filters,
    hidden_weights,
    hidden_biases,
    output_weights,
    output_biases,
    learning_rate
):
    hidden_weight_gradient = np.zeros_like(hidden_weights)
    hidden_bias_gradient = np.zeros_like(hidden_biases)
    output_weight_gradient = np.zeros_like(output_weights)
    output_bias_gradient = np.zeros_like(output_biases)

    total_loss = 0.0

    for image, label in zip(batch_images, batch_labels):
        flattened, hidden_values, probabilities = forward_pass(
            image,
            filters,
            hidden_weights,
            hidden_biases,
            output_weights,
            output_biases
        )

        total_loss += cross_entropy_loss(
            probabilities,
            label
        )

        output_gradient = probabilities.copy()
        output_gradient[label] -= 1

        output_weight_gradient += np.outer(
            hidden_values,
            output_gradient
        )
        output_bias_gradient += output_gradient

        hidden_gradient = output_gradient @ output_weights.T
        hidden_gradient[hidden_values <= 0] = 0

        hidden_weight_gradient += np.outer(
            flattened,
            hidden_gradient
        )
        hidden_bias_gradient += hidden_gradient

    batch_size = len(batch_images)

    hidden_weights -= (
        learning_rate
        * hidden_weight_gradient
        / batch_size
    )

    hidden_biases -= (
        learning_rate
        * hidden_bias_gradient
        / batch_size
    )

    output_weights -= (
        learning_rate
        * output_weight_gradient
        / batch_size
    )

    output_biases -= (
        learning_rate
        * output_bias_gradient
        / batch_size
    )

    average_loss = total_loss / batch_size

    return (
        hidden_weights,
        hidden_biases,
        output_weights,
        output_biases,
        average_loss
    )

def train_one_epoch(
    train_images,
    train_labels,
    filters,
    hidden_weights,
    hidden_biases,
    output_weights,
    output_biases,
    batch_size,
    learning_rate,
    rng
):
    shuffled_images, shuffled_labels = shuffle_data(
        train_images,
        train_labels,
        rng
    )

    losses = []

    batches = create_minibatches(
        shuffled_images,
        shuffled_labels,
        batch_size
    )

    for batch_images, batch_labels in batches:
        (
            hidden_weights,
            hidden_biases,
            output_weights,
            output_biases,
            batch_loss
        ) = train_one_batch(
            batch_images,
            batch_labels,
            filters,
            hidden_weights,
            hidden_biases,
            output_weights,
            output_biases,
            learning_rate
        )

        losses.append(batch_loss)

    average_loss = np.mean(losses)

    return (
        hidden_weights,
        hidden_biases,
        output_weights,
        output_biases,
        average_loss
    )

def evaluate_model(
    images,
    labels,
    filters,
    hidden_weights,
    hidden_biases,
    output_weights,
    output_biases
):
    total_loss = 0.0
    correct = 0
    predictions = []

    for image, label in zip(images, labels):
        _, _, probabilities = forward_pass(
            image,
            filters,
            hidden_weights,
            hidden_biases,
            output_weights,
            output_biases
        )

        total_loss += cross_entropy_loss(
            probabilities,
            label
        )

        prediction = np.argmax(probabilities)
        predictions.append(prediction)

        if prediction == label:
            correct += 1

    predictions = np.array(predictions)

    average_loss = total_loss / len(images)
    accuracy = correct / len(images)
    matrix = build_confusion_matrix(labels, predictions)

    return average_loss, accuracy, matrix

def build_confusion_matrix(
    true_labels: np.ndarray,
    predicted_labels: np.ndarray
) -> np.ndarray:
    matrix = np.zeros((10, 10), dtype=int)

    for true_label, predicted_label in zip(
        true_labels,
        predicted_labels
    ):
        matrix[true_label, predicted_label] += 1

    return matrix

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train the Project 5 convolutional neural network."
    )

    parser.add_argument(
        "epochs",
        type=int,
        help="number of training epochs"
    )

    parser.add_argument(
        "hidden_size",
        type=int,
        help="number of hidden-layer neurons"
    )

    parser.add_argument(
        "batch_size",
        type=int,
        help="minibatch size"
    )

    return parser.parse_args()


def cli() -> None:
    args = parse_args()

    main(
        args.epochs,
        args.hidden_size,
        args.batch_size
    )

def main(
        epochs: int,
        hidden_size: int,
        batch_size: int
) -> None:
    start_cpu_time = time.process_time()
    # A blank 28X28 image with a centered 9X9 square
    image = np.zeros((28,28))
    image[10:19, 10:19] = 1.0

    # 20 filters whose weights are all one
    filters = np.ones((20,9,9))

    print("Image shape:", image.shape)
    print("Filter shape:", filters.shape)

    feature_map = apply_filter(image, filters[0])

    print("Feature map shape:", feature_map.shape)
    print("Maximum feature value:", feature_map.max())

    feature_maps = apply_all_filters(image, filters)

    print("Feature maps shape:", feature_maps.shape)

    # Temp test for loading and verifying filters.txt
    filters_path = ("cs381-project5-data-files/filters.txt")
    filters = load_filters(filters_path)
    print("Loaded filters shape:", filters.shape)

    # Temp text to load one digit file such as train0.csv
    train_path = ("cs381-project5-data-files/train0.csv")
    images, labels = load_digit_file(train_path)

    print("Loaded images shape:", images.shape)
    print("Loaded labels shape:", labels.shape)
    print("Unique labels:", np.unique(labels))

    # Test Combined training set in main()
    data_directory = "cs381-project5-data-files"

    train_images, train_labels = load_dataset(
        data_directory,
        "train"
    )

    print("Training images shape:", train_images.shape)
    print("Training labels shape:", train_labels.shape)
    print("Training label counts:", np.bincount(train_labels))

    valid_images, valid_labels = load_dataset(data_directory, "valid")

    print("Validation images shape:", valid_images.shape)
    print("Validation labels shape:", valid_labels.shape)
    print("Validation label counts:", np.bincount(valid_labels))

    flattened = flatten_feature_maps(feature_maps)

    print("flattened feature maps shape:", flattened.shape)

    k = hidden_size
    rng = np.random.default_rng(0)

    hidden_weights = rng.normal(
        0, 0.01, size=(8000, k)
    )
    hidden_biases = np.zeros(k)

    output_weights = rng.normal(
        0, 0.01, size=(k, 10)
    )
    output_biases = np.zeros(10)

    # Test one real training image using the reusable forward pass
    image = train_images[0]
    label = train_labels[0]

    flattened, hidden_values, probabilities = forward_pass(
        image,
        filters,
        hidden_weights,
        hidden_biases,
        output_weights,
        output_biases
    )

    loss = cross_entropy_loss(
        probabilities,
        label
    )

    print("Probabilities shape:", probabilities.shape)
    print("Probability total:", probabilities.sum())
    print("Loss:", loss)

    learning_rate = 0.01

    best_validation_loss = float("inf")
    best_confusion = None

    for epoch in range(epochs):
        (
            hidden_weights,
            hidden_biases,
            output_weights,
            output_biases,
            training_loss
        ) = train_one_epoch(
            train_images,
            train_labels,
            filters,
            hidden_weights,
            hidden_biases,
            output_weights,
            output_biases,
            batch_size=batch_size,
            learning_rate=learning_rate,
            rng=rng
        )

        (
            validation_loss,
            validation_accuracy,
            confusion
        ) = evaluate_model(
            valid_images,
            valid_labels,
            filters,
            hidden_weights,
            hidden_biases,
            output_weights,
            output_biases
        )

        print(f"Epoch {epoch + 1}/{epochs}")
        print("Training loss:", training_loss)
        print("Validation loss:", validation_loss)
        print("Validation accuracy:", validation_accuracy)

        if validation_loss < best_validation_loss:
            best_validation_loss = validation_loss
            best_confusion = confusion.copy()

    print("Lowest validation loss:", best_validation_loss)
    print("Confusion matrix at lowest loss:")
    print(best_confusion)

    cpu_time = time.process_time() - start_cpu_time
    print("CPU time:", cpu_time)

if __name__ == "__main__":
    cli()