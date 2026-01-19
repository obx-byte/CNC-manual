import base64
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import os


@csrf_exempt
def convert_base64_to_mp3(request):
    if request.method == "POST":
        try:
            data = request.POST.get("base64_data")

            if not data:
                return JsonResponse({"error": "No base64 data provided"}, status=400)

            # Remove base64 header if it exists
            if data.startswith("data:"):
                data = data.split(",")[1]

            # Decode the base64 string
            audio_data = base64.b64decode(data)

            # Define the file path where the MP3 will be saved
            os.makedirs("media", exist_ok=True)
            file_path = os.path.join("media", "output.mp3")

            # Save the decoded data
            with open(file_path, "wb") as file:
                file.write(audio_data)

            return JsonResponse(
                {"message": "MP3 file created successfully!", "file_path": file_path},
                status=200,
            )

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Only POST method is allowed"}, status=405)
