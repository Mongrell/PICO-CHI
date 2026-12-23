"""Keep the pet in a file, so it survives losing power."""
import json
import os

from game.pet import Pet

VERSION = 1


class SaveFile:
    def __init__(self, path):
        self.path = path
        self.spare = path + ".tmp"

    def load(self):
        """Return the saved pet, or None if there is no usable save."""
        # The spare only matters if power was lost in the middle of a save.
        for path in (self.path, self.spare):
            try:
                with open(path) as file:
                    data = json.load(file)
                if data["version"] == VERSION:
                    return Pet.from_dict(data["pet"])
            except (OSError, ValueError, KeyError, TypeError, AttributeError):
                pass
        return None

    def save(self, pet):
        """Write the spare first, so a power cut never ruins the old save.

        Returns False if the file could not be written.
        """
        try:
            with open(self.spare, "w") as file:
                json.dump({"version": VERSION, "pet": pet.to_dict()}, file)
            try:
                os.rename(self.spare, self.path)
            except OSError:
                # Windows will not rename over an existing file.
                os.remove(self.path)
                os.rename(self.spare, self.path)
        except OSError:
            return False
        return True
