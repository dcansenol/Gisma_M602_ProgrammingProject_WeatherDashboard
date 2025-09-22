# In this section we keep the cities we've added to our favorites as a list of lines in "data/favorites.txt".
# read/favors() reads the list of our favorite cities and returns a Python list.
# We add our cities to the list with the read_favrs function. If the city is already saved, we return an eror message.
# we remve the city that was previosly added to our favorites from the list with the remove_fav(city) function.
# this is where we manage the addition and removal of cities from our favorites. Here, we also handle errors with try/except.


import os

FAV = "data/favorites.txt"


class Storage:
    def read_favors(self):
        try:
            if os.path.exists(FAV):
                return [x.strip() for x in open(FAV, encoding="utf-8") if x.strip()]
        except:
            pass
        return []

    def save_favors(self, city):
        city = (city or "").strip()
        if not city or city in self.read_favors():
            return False
        try:
            os.makedirs("data", exist_ok=True)
            with open(FAV, "a", encoding="utf-8") as f:
                f.write(city + "\n")
            return True
        except:
            return False

    def remove_fav(self, city):
        city = (city or "").strip()
        if not city or not os.path.exists(FAV):
            return False
        try:
            items = [x for x in self.read_favors() if x != city]
            with open(FAV, "w", encoding="utf-8") as f:
                f.write("\n".join(items) + ("\n" if items else ""))
            return True
        except:
            return False
