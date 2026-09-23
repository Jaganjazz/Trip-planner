"""
TRIVIVA — AI Travel Planner (Gradio Entrypoint)
From Dream to Itinerary in Seconds
"""

import os
from ui.gradio_app import create_gradio_app

# Instantiate the Gradio Blocks application
demo = create_gradio_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 7860))
    server_name = os.getenv("SERVER_NAME", "0.0.0.0")
    print(f"✈️ Starting TRIVIVA AI Travel Planner on http://{server_name}:{port}")
    demo.launch(server_name=server_name, server_port=port, share=False)
