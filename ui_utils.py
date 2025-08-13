
import os
import base64
import streamlit as st


class UIUtils:
    """
    A utility class that provides reusable UI enhancements for a Streamlit app.
    
    It includes methods to:
    - Set a background image
    - Display a centered logo
    - Apply custom CSS (e.g., blur box styling, Poppins font)

    These methods help maintain a consistent and visually appealing interface.
    """

    @staticmethod
    def add_background(image_path: str):
        """
        Add a background image to the Streamlit app using base64 encoding.

        This method checks if the image exists, encodes it, and applies it
        as the background via inline CSS. It supports fixed attachment and
        full-screen cover mode.

        :param image_path: Path to the local image file
        """
        if os.path.exists(image_path):
            with open(image_path, "rb") as image:
                encoded = base64.b64encode(image.read()).decode()
            st.markdown(f"""
                <style>
                .stApp {{
                    background-image: url("data:image/png;base64,{encoded}");
                    background-size: cover;
                    background-attachment: fixed;
                    font-family: 'Poppins', sans-serif;
                }}
                </style>
            """, unsafe_allow_html=True)

    @staticmethod
    def load_logo(logo_path: str, width: int = 350):
        """
        Display a logo image at the top center of the app.

        Useful for branding or header styling. It renders the image with
        rounded corners and adjustable width.

        :param logo_path: Path to the logo image
        :param width: Width of the image in pixels (default is 350)
        """
        if os.path.exists(logo_path):
            with open(logo_path, "rb") as f:
                logo_base64 = base64.b64encode(f.read()).decode()
            st.markdown(f"""
                <div style='display: flex; justify-content: center; padding-top: 1rem;'>
                    <img src='data:image/png;base64,{logo_base64}' width='{width}' style='border-radius: 20px;'>
                </div>
            """, unsafe_allow_html=True)

    @staticmethod
    def apply_custom_css():
        """
        Inject custom CSS into the Streamlit app.

        Includes:
        - Google Fonts (Poppins)
        - Blur-glass effect box (.blur-box class)
        - Rounded corners, shadows, padding

        This method ensures consistent styling across multiple UI components.
        """
        st.markdown("""
            <style>
                @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;500;700&display=swap');
                .blur-box {
                    background-color: rgba(255, 255, 255, 0.6);
                    backdrop-filter: blur(10px);
                    -webkit-backdrop-filter: blur(10px);
                    padding: 1rem 2rem;
                    border-radius: 20px;
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                    font-family: "Poppins", sans-serif;
                }
            </style>
        """, unsafe_allow_html=True)

    @staticmethod
    def render_centered_text(input_text: str):
        """
        Displays a centered text block on the Streamlit interface.
        with large font size, dark green color, and medium-bold weight.
        """
        st.markdown(f"""
        <div style='display: flex; justify-content: center; margin-top: 0.5rem; margin-bottom: 2rem;'>
            <div class='blur-box' style='font-size: 4rem; color: #004d40; font-weight: 1600; text-align: center;'>
            {input_text}
            </div>
        </div>
        """, unsafe_allow_html=True)

