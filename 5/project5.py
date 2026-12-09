import numpy as np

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

def main() -> None:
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

    filters_path = ("cs381-project5-data-files/filters.txt")

    filters = load_filters(filters_path)

    print("Loaded filters shape:", filters.shape)


if __name__ == "__main__":
    main()