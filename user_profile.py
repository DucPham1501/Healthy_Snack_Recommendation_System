import json
import os
from datetime import datetime
import random

class UserProfile:
    """
    A class to manage user-specific preferences and interactions in a product recommendation app.

    Each user is assigned a unique ID and has their preferences saved to a JSON file.
    Preferences include liked/disliked products, the main selected product, and their health goal.

    JSON files are stored in the specified folder (default: "users").
    """

    def __init__(self, folder="users"):
        """
        Initialize the UserProfile instance.

        Creates a folder to store user profiles if it doesn't exist, assigns a unique ID,
        and loads existing data or initializes a new profile.
        """
        os.makedirs(folder, exist_ok=True)
        self.folder = folder
        self.user_id = self._get_or_create_user_id()
        self.file_path = os.path.join(folder, f"{self.user_id}.json")
        self.data = self._load_or_initialize()

    def _get_or_create_user_id(self):
        """
        Get or generate a user ID.

        In this simplified version, always generates a new ID.
        Future versions may retrieve an existing ID from a session or cookie.

        :return: A unique user ID string.
        """
        return datetime.now().strftime("%Y%m%d%H%M%S%f") + str(random.randint(1000, 9999))

    def _load_or_initialize(self):
        """
        Load user data from the JSON file if it exists.
        Otherwise, create a new profile with empty preferences.

        :return: A dictionary of user data.
        """
        if os.path.exists(self.file_path):
            with open(self.file_path, "r") as f:
                return json.load(f)
        else:
            return {
                "user_id": self.user_id,
                "like_product": [],
                "dislike_product": [],
                "main_product": None,
                "health_goal": None
            }

    def save(self):
        """
        Save the current user data to the JSON file.
        """
        with open(self.file_path, "w") as f:
            json.dump(self.data, f, indent=2)

    def add_like(self, product):
        """
        Add a product to the liked list if not already there, and save changes.

        :param product: The name of the product the user likes.
        """
        if product not in self.data["like_product"]:
            self.data["like_product"].append(product)
            self.save()

    def add_dislike(self, product):
        """
        Add a product to the disliked list if not already there, and save changes.

        :param product: The name of the product the user dislikes.
        """
        if product not in self.data["dislike_product"]:
            self.data["dislike_product"].append(product)
            self.save()

    def reset(self):
        """
        Clear all user preferences (likes, dislikes, selections), and save changes.
        """
        self.data["like_product"] = []
        self.data["dislike_product"] = []
        self.data["main_product"] = None
        self.data["selection"] = None
        self.save()
