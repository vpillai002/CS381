import numpy as np
from pathlib import Path
import time
from collections.abc import Generator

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

def load_filters(file_path: str) -> np.ndarray:
    filter_table = np.loadtxt(file_path, comments="#")
    filters = filter_table.reshape(9,9,20)
    filters = filters.transpose(2,0,1)
    return filters 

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

def relu(values: np.ndarray) -> np.ndarray:
    return np.maximum(0, values) 

def flatten_feature_maps(feature_maps: np.ndarray) -> np.ndarray:
    return feature_maps.reshape(-1)  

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
) -> Generator[tuple[np.ndarray, np.ndarray], None, None]:
    for start in range(0, len(images), batch_size):
        end = start + batch_size

        yield (
            images[start:end],
            labels[start:end]
        )

def train_one_batch(
    batch_images,
    batch_labels,
    filters,
    hidden_weights,
    hidden_biases,
    output_weights,
    output_biases,
    learning_rate
) -> tuple[
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    float
]:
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
) -> tuple[float, float, np.ndarray]:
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

def evaluate_model(
    images,
    labels,
    filters,
    hidden_weights,
    hidden_biases,
    output_weights,
    output_biases
) -> tuple[float, float, np.ndarray]:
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

def get_user_parameters() -> tuple[int, int, int]:
    epochs = int(input("Enter number of epochs (e): "))
    hidden_size = int(input("Enter hidden-layer size (k): "))
    batch_size = int(input("Enter minibatch size (m): "))

    return epochs, hidden_size, batch_size

def main() -> None:
    epochs, hidden_size, batch_size = get_user_parameters()

    start_cpu_time = time.process_time()

    data_directory = "cs381-project5-data-files"

    filters = load_filters(
        f"{data_directory}/filters.txt"
    )

    train_images, train_labels = load_dataset(
        data_directory,
        "train"
    )

    # The supplied evaluation files are named valid*.csv.
    # Treat them as the project test set.
    test_images, test_labels = load_dataset(
        data_directory,
        "valid"
    )

    rng = np.random.default_rng(0)

    hidden_weights = rng.normal(
        0,
        0.01,
        size=(8000, hidden_size)
    )
    hidden_biases = np.zeros(hidden_size)

    output_weights = rng.normal(
        0,
        0.01,
        size=(hidden_size, 10)
    )
    output_biases = np.zeros(10)

    learning_rate = 0.01

    best_test_error = float("inf")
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
            test_loss,
            test_accuracy,
            confusion
        ) = evaluate_model(
            test_images,
            test_labels,
            filters,
            hidden_weights,
            hidden_biases,
            output_weights,
            output_biases
        )

        test_error = 1.0 - test_accuracy

        print(f"Epoch {epoch + 1}/{epochs}")
        print("Training loss:", training_loss)
        print("Test loss:", test_loss)
        print("Test accuracy:", test_accuracy)
        print("Test error:", test_error)

        if test_error < best_test_error:
            best_test_error = test_error
            best_confusion = confusion.copy()

    print("Lowest test error:", best_test_error)
    print("Confusion matrix:")
    print(best_confusion)

    cpu_time = time.process_time() - start_cpu_time
    print("CPU time:", cpu_time)

if __name__ == "__main__":
    main()