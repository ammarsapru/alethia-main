import json

from ..masterReverseImageSearch.results import make_result

# This provider is intentionally disabled in masterReverseImageSearch/collector.py.
# Keep the implementation intact for possible future restoration.

def detect_web(path):
    """Detects web annotations given an image."""
    from google.cloud import vision

    results = []
    client = vision.ImageAnnotatorClient()
    with open(path, "rb") as image_file:
        content = image_file.read()

    image = vision.Image(content=content)

    response = client.web_detection(image=image)
    response_landmarks = client.landmark_detection(image=image)
    landmarks = response_landmarks.landmark_annotations
    if response.error.message:
        raise Exception(
            "{}\nFor more info on error messages, check: "
            "https://cloud.google.com/apis/design/errors".format(response.error.message)
        )
    
    if response.error.message:
        raise Exception(
            "{}\nFor more info on error messages, check: "
            "https://cloud.google.com/apis/design/errors".format(response.error.message)
        )

    print("Landmarks:")

    for landmark in landmarks:
        print(landmark.description)
        for location in landmark.locations:
            lat_lng = location.lat_lng
            print(f"Latitude {lat_lng.latitude}")
            print(f"Longitude {lat_lng.longitude}")

    # Save the response to a JSON file
    # import json
    response_json = type(response).to_json(response)
    with open("response.json", "w") as f:
        f.write(response_json)
    print("\nResponse saved to response.json")

    annotations = response.web_detection

    if annotations.best_guess_labels:
        for label in annotations.best_guess_labels:
            print(f"\nBest guess label: {label.label}")

    if annotations.pages_with_matching_images:
        print(
            "\n{} Pages with matching images found:".format(
                len(annotations.pages_with_matching_images)
            )
        )

        for page in annotations.pages_with_matching_images:
            print(f"\n\tPage url   : {page.url}")
            result = make_result(
                link=page.url,
                title=page.page_title or "",
                provider="google_cloud_vision",
                kind="page",
            )
            if result:
                results.append(result)

            if page.full_matching_images:
                print(
                    "\t{} Full Matches found: ".format(len(page.full_matching_images))
                )

                for image in page.full_matching_images:
                    print(f"\t\tImage url  : {image.url}")
                    result = make_result(
                        link=image.url,
                        title=page.page_title or "",
                        provider="google_cloud_vision",
                        kind="full_matching_image",
                    )
                    if result:
                        results.append(result)

            if page.partial_matching_images:
                print(
                    "\t{} Partial Matches found: ".format(
                        len(page.partial_matching_images)
                    )
                )

                for image in page.partial_matching_images:
                    print(f"\t\tImage url  : {image.url}")
                    result = make_result(
                        link=image.url,
                        title=page.page_title or "",
                        provider="google_cloud_vision",
                        kind="partial_matching_image",
                    )
                    if result:
                        results.append(result)

    if annotations.web_entities:
        print("\n{} Web entities found: ".format(len(annotations.web_entities)))

        for entity in annotations.web_entities:
            print(f"\n\tScore      : {entity.score}")
            print(f"\tDescription: {entity.description}")

    if annotations.visually_similar_images:
        print(
            "\n{} visually similar images found:\n".format(
                len(annotations.visually_similar_images)
            )
        )

        for image in annotations.visually_similar_images:
            print(f"\tImage url    : {image.url}")
            result = make_result(
                link=image.url,
                provider="google_cloud_vision",
                kind="visually_similar_image",
            )
            if result:
                results.append(result)

    if response.error.message:
        raise Exception(
            "{}\nFor more info on error messages, check: "
            "https://cloud.google.com/apis/design/errors".format(response.error.message)
        )

    return results
