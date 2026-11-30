# Register.py

from GamePlayer.GamePlayer import GamePlayer as GamePlayer

from copy import deepcopy

class Register(GamePlayer):
	def __init__(self, dictionary = {}):
		super().__init__()

		# Define the class dictionary as the parameter dictionary
		self.dictionary = dictionary

		# If the class dictionary is empty
		if self.dictionary == {}:
			# Ask for the entry information
			self.Type_Entry_Information()

		# Update the "Entry" dictionary with additional structured data:
		# "Diary Slim": initializes empty fields for Diary Slim related text entries
		# "States": sets the initial state for social network posting as False
		self.dictionary["Entry"].update({
			"Diary Slim": {
				"Text": "",
				"Descriptions": {},
				"Write description": False
			}
		})

		# Define the game variable to make typing the game dictionary easier
		self.game = self.dictionary["Game"]

		# Check the game status
		self.Check_Game_Status()

		# If the user is not replaying the game
		# And they completed the game
		if (
			self.game["States"]["Re-playing"] == False and
			self.game["States"]["Completed game"] == True
		):
			# Check the game dates
			self.Check_Game_Dates()

		# Import some sub-classes
		self.Import_Sub_Classes()

		# Ask the user if it wants to write a description for the gaming session
		self.Ask_For_Gaming_Session_Description()

		# Register the gaming session inside the "Play History" database in the JSON format
		self.Register_In_JSON()

		# Create the entry file for the gaming session
		self.Create_Entry_File()

		# Create the entry files inside their corresponding year folders
		self.Add_Entry_File_To_Year_Folder()

		# Create the Diary Slim text for the gaming session
		self.Define_Diary_Slim_Text()

		# Post about the gaming session on the social networks
		self.Post_On_The_Social_Networks()

		# Write the information about the gaming session on Diary Slim
		self.Write_On_Diary_Slim()

		# Update the statistic about the gaming session played
		self.Update_Statistic()

		# Show the information about the gaming session
		self.Show_Information(self.dictionary)

		# Re-initiate the root class to update the files
		del self.folders

		super().__init__()

	def Type_Entry_Information(self):
		# Select the game type and the game if the dictionary is empty
		if self.dictionary == {}:
			# Ask the user to select a game type and game
			self.dictionary = self.Select_Game_Type_And_Game()

		# Create a shortcut to the "Game" dictionary
		self.game = self.dictionary["Game"]

		# Import the "Play" class and set it as an attribute of this class
		if hasattr(self, "Play") == False:
			from GamePlayer.Play import Play as Play

			self.Play = Play

		# Define the "Register" class inside the "Play" class as None so it does not get run
		setattr(self.Play, "Register", None)

		# Define the "dictionary" of the "Play" class as the local dictionary inside this "Register" class
		setattr(self.Play, "dictionary", self.dictionary)

		# Run the Play class to define the session variables
		self.Play()

		# Get the dictionary from the "Play" class with the session and time related keys
		self.dictionary = self.Play.dictionary

	def Import_Sub_Classes(self):
		# Import the "importlib" module
		import importlib

		# Define the sub-classes to be imported
		sub_classes = [
			"Social_Networks.Open_Social_Network"
		]

		# Iterate through the list of sub-classes
		for class_title in sub_classes:
			# Define the module title as the sub-class title
			module_title = class_title

			# If there is a dot in the module title
			if "." in module_title:
				# Split the module title to get the actual module title
				module_title = module_title.split(".")[0]

				# Split the sub-class title to get the actual sub-class title
				class_title = class_title.split(".")[1]

			# Import the module of the class
			module = importlib.import_module("." + class_title, module_title)

			# Get the class object inside the module
			class_object = getattr(module, class_title)

			# Add the class object to the root class
			setattr(self, class_title, class_object)

	def Ask_For_Gaming_Session_Description(self):
		# Ask the user if it wants to write a description for the gaming session
		print()
		print(self.separators["5"])

		# If the "Testing" switch is False
		if self.switches["Testing"] == False:
			self.dictionary["Entry"]["Diary Slim"]["Write description"] = self.Input.Yes_Or_No(self.language_texts["write_a_description_for_the_gaming_session"])

		# Else, define it as True
		else:
			self.dictionary["Entry"]["Diary Slim"]["Write description"] = True

		# If the user wants to write a description
		if self.dictionary["Entry"]["Diary Slim"]["Write description"] == True:
			# Define the keyword parameters dictionary
			parameters = {
				"line_options_parameter": {
					"print": True,
					"next_line": False,
					"show_finish_text": True
				}
			}

			# Iterate through the language keys and dictionaries
			for small_language, language in self.languages["Dictionary"].items():
				# If the language is not the first one
				if small_language != self.languages["Small"][0]:
					# Enumerate the lines
					parameters["line_options_parameter"]["enumerate"] = True
					parameters["line_options_parameter"]["enumerate_text"] = False

					# Get the last description
					last_description = list(self.dictionary["Entry"]["Diary Slim"]["Descriptions"].values())[0]

					# Define the number of needed lines as the number of lines of the previous description
					parameters["length"] = last_description["length"]

				# Get the current language translated to the user language
				translated_language = language["Translated"][self.language["Small"]]

				# Define the type text
				type_text = self.Language.language_texts["description_in_{}"] + ":"

				# Format it
				type_text = type_text.format(translated_language)

				# If the "Testing" switch is False
				if self.switches["Testing"] == False:
					# Ask the user to type a session description
					self.dictionary["Entry"]["Diary Slim"]["Descriptions"][small_language] = self.Input.Lines(type_text, **parameters)

				# Else, define a default session description
				else:
					# Define the description text
					description = "[" + self.Language.texts["description, title()"][small_language] + "]"

					# Show it
					print()
					print(type_text)
					print(description)

					# Define it inside the "Descriptions" dictionary
					self.dictionary["Entry"]["Diary Slim"]["Descriptions"][small_language] = {
						"lines": [
							description
						],
						"string": description,
						"length": 1
					}

	def Register_In_JSON(self):
		# Create a shortcut to the plural form of the game type in English and make a sanitized version
		self.game_type = self.dictionary["Type"]["Type"]["en"]
		self.sanitized_game_type = self.game_type.lower().replace(" ", "_")

		# ---------- #

		# Re-read the main JSON files to retrieve the most up-to-date data
		self.dictionaries["Sessions"] = self.JSON.To_Python(self.folders["Play History"]["Current year"]["Sessions"])
		self.dictionaries["Game type"][self.game_type] = self.JSON.To_Python(self.folders["Play History"]["Current year"]["By game type"][self.sanitized_game_type]["Sessions"])
		self.dictionaries["Played"] = self.JSON.To_Python(self.game["Folders"]["Played"]["entries"])

		# If the game has sub-games
		if self.game["States"]["Has sub-games"] == True:
			# Get the "Sub-game played" dictionary
			self.dictionaries["Sub-game played"] = self.JSON.To_Python(self.game["Sub-game"]["Folders"]["Played"]["entries"])

		# Re-read the game "Played" JSON file to retrieve the most up-to-date data
		self.game["Played"] = self.JSON.To_Python(self.game["Folders"]["Played"]["entries"])

		# ---------- #

		# Define the "First gaming session in the year" state as False by default
		self.game["States"]["First gaming session in the year"] = False

		# If the total number of entries is zero, the gaming session is the first one in the year
		if self.dictionaries["Sessions"]["Numbers"]["Total"] == 0:
			self.game["States"]["First gaming session in the year"] = True

		# Define the "First gaming session by game type in the year" state as False by default
		self.game["States"]["First gaming session by game type in the year"] = False

		# If the total number of game type entries is zero, the gaming session by game type is the first one in the year
		if self.dictionaries["Game type"][self.game_type]["Numbers"]["Total"] == 0:
			self.game["States"]["First gaming session by game type in the year"] = True

		# ---------- #

		# Create a local list of dictionaries to update
		dictionaries_to_update = [
			self.dictionaries["Sessions"],
			self.dictionaries["Game type"][self.game_type],
			self.dictionaries["Played"]
		]

		# If the game has sub-games
		if self.game["States"]["Has sub-games"] == True:
			# Add the "Sub-game played" dictionary
			dictionaries_to_update.append(self.dictionaries["Sub-game played"])

		# Increment the total count for entries, game type entries, game played, and sub-game played entries
		for current_dict in dictionaries_to_update:
			current_dict["Numbers"]["Total"] += 1

			# If the "By game type" key exists, increment the count for the specific game type
			if "By game type" in current_dict["Numbers"]:
				current_dict["Numbers"]["By game type"][self.game_type] += 1

		# ---------- #

		# Define shortcuts for the total entries number and the entry times
		entries_number = self.dictionaries["Sessions"]["Numbers"]["Total"]
		entry_time = self.dictionary["Entry"]["Times"]["Finished playing"]["Formats"]["HH:MM DD/MM/YYYY"]

		# Define the entry "Name" dictionary
		self.dictionary["Entry"]["Name"] = {}

		# Define the template for the entry name
		template = "{}. {} ({})"

		# Iterate through the list of small languages
		for language in self.languages["Small"]:
			# Get the language game type
			language_game_type = self.dictionary["Type"]["Type"][language]

			# Define the list of items to use to format the template
			items = [
				entries_number,
				language_game_type,
				entry_time
			]

			# Format the template with the list of items, making the entry name
			entry_name = template.format(*items)

			# Create the language entry name dictionary
			dictionary = {
				"Normal": entry_name,
				"Sanitized": entry_name.replace(":", ";").replace("/", "-")
			}

			# Add the dictionary to the "Languages" dictionary
			self.dictionary["Entry"]["Name"][language] = dictionary

		# Add the entry name to the "Entries" lists in each dictionary
		for current_dict in dictionaries_to_update:
			if self.dictionary["Entry"]["Name"]["en"]["Normal"] not in current_dict["Entries"]:
				current_dict["Entries"].append(self.dictionary["Entry"]["Name"]["en"]["Normal"])

		# ---------- #

		# Update the total number of entries in all dictionaries based on the length of the "Entries" list
		for current_dict in dictionaries_to_update:
			current_dict["Numbers"]["Total"] = len(current_dict["Entries"])

		# ---------- #

		# Define the local game and sub-game titles to remove some keys from them
		game_titles = self.game["Titles"].copy()

		# Define the list of titles to remove some keys
		titles = [
			game_titles
		]

		sub_game_titles = []

		if "Sub-game" in self.game:
			sub_game_titles = self.game["Sub-game"]["Titles"].copy()

			titles.append(sub_game_titles)

		# ---------- #

		# Remove specified keys from each title dictionary
		for current_dict in titles:
			# Remove the "Language" and "Language sanitized" keys
			current_dict.pop("Language")
			current_dict.pop("Language sanitized")

			# Remove specific language keys
			for key in ["ja", "Sanitized"]:
				current_dict.pop(key, None) # Use None to avoid KeyError if the key does not exist

			# Remove language keys that match the original or romanized titles
			for language in self.languages["Small"]:
				if language in current_dict:
					if (
						current_dict["Original"] == current_dict[language] or
						("Romanized" in current_dict and current_dict["Romanized"] == current_dict[language])
					):
						current_dict.pop(language, None) # Use None to avoid KeyError if the key does not exist

		# ---------- #

		# Get the normal entry name from the dictionary
		self.entry_name = self.dictionary["Entry"]["Name"]["en"]["Normal"]

		# Add the "Entry" dictionary to the "Dictionary" dictionary
		self.dictionaries["Sessions"]["Dictionary"][self.entry_name] = {
			"Gaming session number": self.dictionaries["Sessions"]["Numbers"]["Total"], # The number of the gaming session, by year
			"Gaming session number by game type": self.dictionaries["Game type"][self.game_type]["Numbers"]["Total"], # The number of the gaming session by game type and by year
			"Game type": self.game_type, # The game type
			"Times": deepcopy(self.dictionary["Entry"]["Times"]), # The dictionary of the played times, including the started and finished playing time and the duration between those two
			"Entry": self.dictionary["Entry"]["Name"]["en"]["Normal"], # The English name of the entry
			"Game titles": game_titles, # The dictionary of the game titles
			"Sub-game titles": sub_game_titles, # The dictionary of the sub-game titles
			"Platform": self.game["Platform"]["en"], # The platform where the game was played
			"Gaming environment": self.game["Gaming environment"]["en"] # The gaming environment where the game was played
		}

		# Create a shortcut to the entry dictionary
		self.entry_dictionary = self.dictionaries["Sessions"]["Dictionary"][self.entry_name]

		# ---------- #

		# Define a list of time keys
		time_keys = [
			"Started playing",
			"Finished playing",
			"Finished playing (UTC)"
		]

		# Iterate through the list of time types
		for time_key in time_keys:
			# Define the timezone key as "Timezone"
			timezone_key = "Timezone"

			# Define the format as the timezone one
			format = "HH:MM DD/MM/YYYY"

			# If the "UTC" text is inside the time key
			if "UTC" in time_key:
				# Update the timezone key to be the UTC one
				timezone_key = "UTC"

				# Define the format as the UTC one
				format = "YYYY-MM-DDTHH:MM:SSZ"

			# Get the time for the current time type, timezone, and format
			time = self.entry_dictionary["Times"][time_key][timezone_key]["DateTime"]["Formats"][format]

			# Update the entry dictionary with the obtained time
			self.entry_dictionary["Times"][time_key] = time

		# Create a shortcut to the "Gaming session duration" dictionary
		dictionary = self.entry_dictionary["Times"]["Gaming session duration"]

		# Update the dictionary
		self.entry_dictionary["Times"]["Gaming session duration"] = {
			**dictionary["Difference"], # Extract the keys and values of the "Difference" dictionary
			"Text": dictionary["Text"]
		}

		# ---------- #

		# Remove the game "Sub-game titles" key from the dictionary if:
		# 1. The game does not contain sub-games
		# 2. The game contains sub-games and the sub-game is the root game
		if (
			self.game["States"]["Has sub-games"] == False or
			self.game["States"]["Has sub-games"] == True and
			self.game["Sub-game"]["Title"] == self.game["Title"]
		):
			self.dictionaries["Sessions"]["Dictionary"][self.entry_name].pop("Sub-game titles")

		# ---------- #

		# Define shortcuts for the game platform and gaming environment
		platform = self.game["Platform"]
		gaming_environment = self.game["Gaming environment"]

		# If the game platform and gaming environment are the same
		if platform == gaming_environment:
			# Remove the "Gaming environment" key from the entry dictionary
			self.dictionaries["Sessions"]["Dictionary"][self.entry_name].pop("Gaming environment")

		# ---------- #

		# Get the "States" dictionary with its states and state texts using the "Define_States_Dictionary" root method
		self.dictionary["States"] = self.Define_States_Dictionary(self.dictionary)

		# Add the "States" dictionary to the entry dictionary if it is not empty
		if self.dictionary["States"]["States"] != {}: # Check if the "States" dictionary is not empty
			self.dictionaries["Sessions"]["Dictionary"][self.entry_name]["States"] = self.dictionary["States"]["States"]

		# Add the entry dictionary to the game type and played entry dictionaries
		for current_dict in dictionaries_to_update:
			if current_dict != self.dictionaries["Sessions"]: # Ensure we do not update the "Entries" dictionary itself
				current_dict["Dictionary"][self.entry_name] = self.dictionaries["Sessions"]["Dictionary"][self.entry_name].copy()

		# ---------- #

		# Update the root current year"Entries.json" file
		self.JSON.Edit(self.folders["Play History"]["Current year"]["Sessions"], self.dictionaries["Sessions"])

		# Update the type current year "Entries.json" file
		self.JSON.Edit(self.dictionary["Type"]["Folders"]["By game type"]["Sessions"], self.dictionaries["Game type"][self.game_type])

		# Update the game "Played.json" file
		self.JSON.Edit(self.game["Folders"]["Played"]["entries"], self.dictionaries["Played"])

		if self.game["States"]["Has sub-games"] == True:
			# Update the sub-game "Played.json" file
			self.JSON.Edit(self.game["Sub-game"]["Folders"]["Played"]["entries"], self.dictionaries["Sub-game played"])

		# ---------- #

		# Make a list of "Entry list.txt" files to add to
		files = [
			self.folders["Play History"]["Current year"]["Entry list"],
			self.dictionary["Type"]["Folders"]["By game type"]["Entry list"],
			self.game["Folders"]["Played"]["entry_list"]
		]

		# If the game has sub-games
		if self.game["States"]["Has sub-games"] == True:
			# Add the played "Entry list.txt" file of the sub-game
			files.append(self.game["Sub-game"]["Folders"]["Played"]["entry_list"])

		# Iterate through those files
		for file in files:
			# Get the lines of the file
			lines = self.File.Contents(file)["Lines"]

			# If the entry name is not inside the text file, add it
			if self.entry_name not in lines:
				self.File.Edit(file, self.entry_name, "a")

	def Create_Entry_File(self):
		# This is a template for organizing the gaming session information in a text file
		# Each section contains placeholders that should be replaced with actual data
		# The structure includes details about the game, game type, playing times and states
		# Optional values are indicated in parentheses

		# Gaming session number:
		# [Gaming session number]
		# 
		# Gaming session number by game type:
		# [Gaming session number by game type]
		# 
		# Game type:
		# [Game type]
		# 
		# Entry:
		# [Gaming session number. Game type (Finished playing time)]
		# 
		# Game titles:
		# [Game titles]
		# 
		# (
		# Sub-game titles:
		# [Sub-game titles]
		# )
		#
		# Platform:
		# [Platform]
		# 
		# (
		# Gaming environment:
		# [Gaming environment]
		# )
		# 
		# When I started playing:
		# [Started playing time in local timezone]
		# 
		# When I finished playing:
		# [Finished playing time in the local timezone]
		# 
		# When I finished playing (UTC):
		# [Finished playing time in the UTC time]
		# 
		# Gaming session duration:
		# [Gaming session duration]
		#
		# Gaming session description:
		# [Gaming session description]
		# 
		# (
		# States:
		# [State texts]
		# )

		# Define the gaming session folder, file name, and file by game type
		by_game_type_folder = self.dictionary["Type"]["Folders"]["By game type"]["Files"]["root"]
		file_name = self.dictionary["Entry"]["Name"]["en"]["Sanitized"]
		file = by_game_type_folder + file_name + ".txt"

		# Create the gaming session file inside the "By game type" folder
		self.File.Create(file)

		# ---------- #

		# Define the dictionary for the gaming session texts
		self.dictionary["Entry"]["Text"] = {
			"General": self.Define_File_Text("General")
		}

		# Fill the entry "Text" dictionary with the entry texts of each language
		for language in self.languages["Small"]:
			self.dictionary["Entry"]["Text"][language] = self.Define_File_Text(language)

		# ---------- #

		# Write the general entry text into the general entry file
		self.File.Edit(file, self.dictionary["Entry"]["Text"]["General"], "w")

		# ---------- #

		# Define the entry file for the "Played" folder of the game folder
		played_folder = self.game["Folders"]["Played"]["files"]["root"]
		file_name = self.dictionary["Entry"]["Name"][self.language["Small"]]["Sanitized"] + ".txt"
		file = played_folder + file_name

		# Create the played entry file
		self.File.Create(file)

		# Write the entry text in the user's language into the played entry file
		self.File.Edit(file, self.dictionary["Entry"]["Text"][self.language["Small"]], "w")

		# ---------- #

		# If the game has sub-games
		if self.game["States"]["Has sub-games"] == True:
			# Define the entry file for the "Played" folder of the sub-game folder
			played_folder = self.game["Sub-game"]["Folders"]["Played"]["files"]["root"]
			file_name = self.dictionary["Entry"]["Name"][self.language["Small"]]["Sanitized"] + ".txt"
			file = played_folder + file_name

			# Create the played sub-game entry file
			self.File.Create(file)

			# Write the entry text in the user's language into the played sub-game entry file
			self.File.Edit(file, self.dictionary["Entry"]["Text"][self.language["Small"]], "w")

	def Define_Titles(self, language_parameter, language, titles_dictionary):
		# Initialize a variable to hold the game or sub-game titles
		game_titles = []

		# Initialize the key to access the original game or sub-game title
		key = "Original"

		# Check if there is a romanized title available
		if "Romanized" in titles_dictionary:
			# If a romanized title exists, add the original title to the list of titles
			game_titles.append(titles_dictionary["Original"])

			# Update the key to access the romanized title for later use
			key = "Romanized"

		# Add the original or romanized title to the list of titles
		game_titles.append(titles_dictionary[key])

		# Check if the language parameter is "General"
		# And if the language title is different from the original or romanized title
		if (
			language_parameter == "General" and
			titles_dictionary["Language"] != titles_dictionary[key]
		):
			# Add the language title to the list of titles
			game_titles.append(titles_dictionary["Language"])

			# Iterate through the list of small languages
			for local_language in self.languages["Small"]:
				# Check if the local language exists in the titles dictionary
				# And if the title in that language is different from the language title
				if (
					local_language in titles_dictionary and
					titles_dictionary[local_language] != titles_dictionary["Language"]
				):
					# Add the current local language title to the list of titles
					game_titles.append(titles_dictionary[local_language])

		# Check if the language parameter is not "General"
		# And if the specified language exists in the game or sub-game titles dictionary
		if (
			language_parameter != "General" and
			language in titles_dictionary
		):
			# Add the language title to the list of titles
			game_titles.append(titles_dictionary[language])

		# Return the list of titles
		return game_titles

	def Define_File_Text(self, language_parameter = None):
		# Check if a specific language parameter is provided
		if language_parameter != "General":
			# Define the local language as the language parameter
			language = language_parameter # Use the provided language parameter

		# If the language parameter is "General", use the user language
		if language_parameter == "General":
			language = self.language["Small"]

		# ---------- #

		# Define the list of entry text lines
		lines = [
			# Add the gaming session number
			self.texts["gaming_session_number"][language] + ":" + "\n" + str(self.dictionaries["Sessions"]["Numbers"]["Total"]) + "\n",

			# Add the gaming session number by game type
			self.texts["gaming_session_number_by_game_type"][language] + ":" + "\n" + str(self.dictionaries["Game type"][self.game_type]["Numbers"]["Total"]) + "\n",

			# Add the game type
			self.texts["game_type"][language] + ":" + "\n" + self.dictionary["Type"]["Type"][language] + "\n",

			# Add the entry text and the entry name
			self.Language.texts["entry, title()"][language] + ":" + "\n" + self.dictionary["Entry"]["Name"]["en"]["Normal"] + "\n"
		]

		# ---------- #

		# Define the game titles
		game_titles = self.Define_Titles(language_parameter, language, self.game["Titles"])

		# Determine the appropriate game title text based on the list of game titles
		text = self.texts["game_title"][language]

		# If it has more than one title, use the plural text
		if len(game_titles) > 1:
			text = self.texts["game_titles"][language]

		# Add a newline and the "game title(s)" text
		lines.append(text + ":" + "\n" + "{}")

		# ---------- #

		# If the game has sub-games
		# And the sub-game title is not the same as the game title
		if (
			self.game["States"]["Has sub-games"] == True and
			self.game["Sub-game"]["Title"] != self.game["Title"]
		):
			# Define the sub-game titles
			sub_game_titles = self.Define_Titles(language_parameter, language, self.game["Sub-game"]["Titles"])

			# Determine the appropriate sub-game title text based on the list of sub-game titles
			text = self.game["Sub-games"]["Texts"]["Singular"][language]

			# If it has more than one title, use the plural text
			if len(sub_game_titles) > 1:
				text = self.game["Sub-games"]["Texts"]["Singular"][language]

			# Add a newline and the sub-game title text
			lines.append(text + ":" + "\n" + "{}")

		# ---------- #

		# Add the "Platform" text and the platform where the user played the game
		lines.append(self.Language.texts["platform, title()"][language] + ":" + "\n" + self.game["Platform"][language] + "\n")

		# ---------- #

		# Define shortcuts for the game platform and gaming environment
		platform = self.game["Platform"]
		gaming_environment = self.game["Gaming environment"]

		# If the game platform and gaming environment are not the same
		if platform != gaming_environment:
			# Add the "Gaming environment" text and the gaming environment where the user played the game
			lines.append(self.texts["gaming_environment"][language] + ":" + "\n" + gaming_environment[language] + "\n")

		# ---------- #

		# Add the "When I started playing" (local timezone) title and format string
		started_playing_text = self.texts["when_i_started_playing"][language] + ":" + "\n" + "{}"
		lines.append(started_playing_text)

		# Add the "When I finished playing" (local timezone) title and format string
		finished_playing_timezone_text = self.texts["when_i_finished_playing"][language] + ":" + "\n" + "{}"
		lines.append(finished_playing_timezone_text)

		# Add the "When I finished playing (UTC)" title and format string
		finished_playing_utc_text = self.texts["when_i_finished_playing"][language] + " (" + self.Date.texts["utc"][language] + ")" + ":" + "\n" + "{}"
		lines.append(finished_playing_utc_text)

		# Add the "Gaming session duration" title and format string
		duration_text = self.Language.texts["gaming_session_duration"][language] + ":" + "\n" + "{}"
		lines.append(duration_text)

		# ---------- #

		# If the user wrote a description for the gaming session
		if self.dictionary["Entry"]["Diary Slim"]["Write description"] == True:
			# Define the gaming session description text as the plural one by default
			text = self.texts["gaming_session_descriptions"][language]
			line_break = "\n\n"

			# If the language parameter is not "General"
			if language_parameter != "General":
				# Define the gaming session description text as the singular one
				text = self.texts["gaming_session_description"][language]
				line_break = "\n"

			# Add the gaming session description and the line break(s) with a format character
			lines.append("\n" + text + ":" + line_break + "{}")

		# ---------- #

		# If there are state texts to be added
		if self.dictionary["States"]["Texts"] != {}:
			# Define the text as "States:" and line breaks
			text = "\n" + self.Language.texts["states, title()"][language] + ":" + "\n"

			# Get the list of state keys
			keys = list(self.dictionary["States"]["Texts"].keys())

			# Iterate through the list of state keys
			for key in keys:
				# Get the text for the current state in the local language
				language_text = self.dictionary["States"]["Texts"][key][language]

				# Add the current state text to the local text
				text += language_text

				# If the state is not the last one
				if key != keys[-1]:
					# Add a line break to the local text
					text += "\n"

			# Append the constructed state text to the list of lines
			lines.append(text)

		# ---------- #

		# Define items to be added to file text format
		items = []

		# ---------- #

		# Now create the string with the game titles to add to the list of items
		titles = "\n".join(game_titles) + "\n"

		# Add the game titles to the list of items
		items.append(titles)

		# ---------- #

		# If the game has sub-games
		# And the sub-game title is not the same as the game title
		if (
			self.game["States"]["Has sub-games"] == True and
			self.game["Sub-game"]["Title"] != self.game["Title"]
		):
			# Remove ": " from the beginning of the titles, if it exists
			sub_game_titles = [title.lstrip(": ") for title in sub_game_titles]

			# Now create the string with the sub-game titles to add to the list of items
			titles = "\n".join(sub_game_titles) + "\n"

			# Add the sub-game titles to the list of items
			items.append(titles)

		# ---------- #

		# Add the started playing time
		items.append(self.entry_dictionary["Times"]["Started playing"] + "\n")

		# Iterate over the relevant keys to obtain the times
		for time_key in ["Finished playing", "Finished playing (UTC)"]:
			# Check if the key exists
			if time_key in self.dictionary["Entry"]["Times"]:
				# Define the timezone key as "Timezone"
				timezone_key = "Timezone"

				# Define the format as the timezone one
				format = "HH:MM DD/MM/YYYY"

				# If the "UTC" text is inside the time key
				if "UTC" in time_key:
					# Update the timezone key to be the UTC one
					timezone_key = "UTC"

					# Define the format as the UTC one
					format = "YYYY-MM-DDTHH:MM:SSZ"

				# Retrieve the formatted datetime string from the "Times" dictionary,
				# using the specified time key (e.g., "Finished playing"), timezone key (e.g., "UTC"),
				# and format (e.g., "YYYY-MM-DDTHH:MM:SSZ")
				time = self.dictionary["Entry"]["Times"][time_key][timezone_key]["DateTime"]["Formats"][format]

				# Append the times to the list of items
				items.append(time + "\n")

		# Add the gaming session duration (the difference between the start and finished playing times)
		items.append(self.entry_dictionary["Times"]["Gaming session duration"]["Text"][language])

		# ---------- #

		# If the user wrote a description for the gaming session
		if self.dictionary["Entry"]["Diary Slim"]["Write description"] == True:
			# Define an empty string to add the descriptions to
			descriptions = ""

			# Create a shortcut to the descriptions dictionary
			descriptions_dictionary = self.dictionary["Entry"]["Diary Slim"]["Descriptions"]

			# Define the description to be added based on the language
			# Only the description for the current language
			if language_parameter != "General":
				descriptions = descriptions_dictionary[language]["string"]

			# Or all language descriptions
			else:
				# Iterate through the language keys and dictionaries
				for small_language, local_language in self.languages["Dictionary"].items():
					# Create a shortcut to the full language
					full_language = local_language["Full"]

					# Add the full language and the language description to the root descriptions text
					descriptions += full_language + ":" + "\n" + descriptions_dictionary[small_language]["string"]

					# If the local language is not the last language in the list
					if small_language != self.languages["Small"][-1]:
						# Add two line breaks to the root descriptions text
						descriptions += "\n\n"

			# Add the descriptions to the list of items
			items.append(descriptions)

		# ---------- #

		# Define the language entry text by converting the list of lines to a single text block
		file_text = self.Text.From_List(lines)

		# Return the formatted text with the items, including the times
		return file_text.format(*items)

	def Add_Entry_File_To_Year_Folder(self):
		# Iterate through the list of small languages
		for language in self.languages["Small"]:
			# Create a shortcut to the folder
			folder = self.current_year["Folders"][language]["Gaming sessions"]

			# Define the game type folder name
			game_type_folder = self.dictionary["Type"]["Type"][language]

			# Define and create the game type folder
			folder["Game type"] = {
				"root": folder["root"] + game_type_folder + "/"
			}

			self.Folder.Create(folder["Game type"]["root"])

			# Update the folder to be the game type folder
			folder = folder["Game type"]

			# Get the entry file name
			entry_file_name = self.dictionary["Entry"]["Name"][language]["Sanitized"]

			# Define and create the entry file
			folder["Entry file"] = folder["root"] + entry_file_name + ".txt"
			self.File.Create(folder["Entry file"])

			# Write the entry text in the current language inside the year entry file
			self.File.Edit(folder["Entry file"], self.dictionary["Entry"]["Text"][language], "w")

			# ---------- #

			# Create the "First of the Year" entry file
			if self.game["States"]["First gaming session by game type in the year"] == True:
				# Define the folder shortcut
				folder = self.current_year["Folders"][language]["Firsts of the year"]["Gaming sessions"]

				# Define and create the "First of the Year" entry file
				folder["Entry file"] = folder["root"] + entry_file_name + ".txt"
				self.File.Create(folder["Entry file"])

				# Write the entry text by language inside the "First of the Year" entry file
				self.File.Edit(folder["Entry file"], self.dictionary["Entry"]["Text"][language], "w")

	def Check_Game_Status(self):
		# Define the game type variable for faster typing
		self.game_type = self.dictionary["Type"]["Type"]["en"]

		# Define the "Ask if the game was completed" state as True
		self.game["States"]["Ask if the game was completed"] = True

		# Define the list of game types that do not have an ending
		game_types_without_ending = []

		# Define the keys for those game types
		keys = [
			"FPS",
			"Idle Clicker",
			"Multiplayer",
			"Rhythm",
			"RPG",
			"Survival"
		]

		# Iterate through the list of keys
		for key in keys:
			# Get the English game type
			game_type = self.game_types["Dictionary"][key]["Type"]["en"]

			# Add it to the list of game types
			game_types_without_ending.append(game_type)

		# If the game type is inside the list of game types with no ending
		if self.game_type in game_types_without_ending:
			# Define the "Ask if the game was completed" state as False
			self.game["States"]["Ask if the game was completed"] = False

		# If the "Ask if the game was completed" state is True
		if self.game["States"]["Ask if the game was completed"] == True:
			# Ask if the user completed the whole game
			self.game["States"]["Completed game"] = self.Input.Yes_Or_No(self.language_texts["did_you_finished_the_whole_game"])

		# If the user completed the whole game
		if self.game["States"]["Completed game"] == True:
			# Update the status key in the game details to be the "Completed" one
			self.Change_Status(self.dictionary)

	def Check_Game_Dates(self):
		# Completed game time and date template
		template = self.language_texts["when_i_finished_playing"] + ":" + "\n" + \
		self.dictionary["Entry"]["Times"]["Finished playing"]["Formats"]["HH:MM DD/MM/YYYY"] + "\n" + \
		"\n" + \
		self.Date.language_texts["duration, title()"] + ":" + "\n" + \
		"{}"

		# Gets the date that the user started and finished playing the game and writes it to the game dates text file
		if self.game["States"]["Completed game"] == True:
			# Gets the game dates from the game dates file
			self.game["Dates"] = self.File.Dictionary(self.game["Folders"]["dates"], next_line = True)

			# Define the key to search for the date
			key = self.language_texts["when_i_started_playing"]

			# Get the started playing time
			self.game["Started playing"] = self.Date.To_UTC(self.Date.From_String(self.game["Dates"][key], format = "%H:%M %d/%m/%Y"))

			# Define time spent playing using started playing time and finished playing time
			self.game["Time spent playing"] = self.Date.Difference(self.game["Started playing"], self.dictionary["Entry"]["Times"]["Finished playing (UTC)"])["Text"][self.language["Small"]]

			if self.game["Time spent playing"][0] + self.game["Time spent playing"][1] == ", ":
				self.game["Time spent playing"] = self.game["Time spent playing"][2:]

			# Format the time template
			self.game["Formatted datetime template"] = "\n\n" + template.format(self.game["Time spent playing"])

			# Read the game dates file
			self.game["Finished playing text"] = self.File.Contents(self.game["Folders"]["dates"])["string"]

			# Add the time template to the game dates text
			self.game["Finished playing text"] += self.game["Formatted datetime template"]

			# Update the game dates text file
			self.File.Edit(self.game["Folders"]["dates"], self.game["Finished playing text"], "w")

			text = self.game_types["Genders"][self.language["Small"]]["masculine"]["the"] + " " + self.language_texts["game, title()"].lower()

			# Add the time template to the Diary Slim text
			self.game["Finished playing text"] = self.game["Finished playing text"].replace(self.language_texts["when_i_started_playing"], self.language_texts["when_i_started_playing"] + " " + text)

			self.dictionary["Entry"]["Diary Slim"]["Dates"] = "\n\n" + self.game["Finished playing text"]

	def Define_Diary_Slim_Text(self):
		# Define the text template as "I played the {} game called {} for {}."
		template = self.language_texts["i_played_the_{}_game_called_{}_for_{}"] + "."

		# Define the list of items to use to format the text template
		items = [
			# The lowercase game type in the user language
			self.dictionary["Type"]["Type"][self.language["Small"]].lower(),

			# The game title in the user language
			self.game["Titles"]["Language"],

			# The gaming session duration text in the user language
			self.dictionary["Entry"]["Times"]["Gaming session duration"]["Text"][self.language["Small"]]
		]

		# If the game has sub-games (like DLCs)
		# And the sub-game title is not the root game title
		if (
			self.game["States"]["Has sub-games"] == True and
			self.game["Sub-game"]["Title"] != self.game["Title"]
		):
			# Then replace the root game title with the sub-game title with the root game title
			items[1] = self.game["Sub-game"]["With game title"]["Language"]

		# Format the text template with the list of items to create the Diary Slim text
		self.dictionary["Entry"]["Diary Slim"]["Text"] = template.format(*items)

		# ---------- #

		# If the user wrote a description for the gaming session
		if self.dictionary["Entry"]["Diary Slim"]["Write description"] == True:
			# Then add the session description to the Diary Slim text
			self.dictionary["Entry"]["Diary Slim"]["Text"] += "\n\n" + self.dictionary["Entry"]["Diary Slim"]["Descriptions"][self.language["Small"]]["string"]

		# ---------- #

		# Define the first hashtags to add to the Diary Slim text
		hashtags = "#Stake2 #Brasil #Play_History #Games"

		# Get the game title
		game_title = self.Get_Game_Title(self.dictionary)

		# Remove accents from the game title using the "Remove_Accents" method of the "Text" utility class
		game_title = self.Text.Remove_Accents(game_title)

		# Remove spaces
		game_title = game_title.replace(" ", "")

		# Remove special characters
		game_title = self.Text.Remove_Special_Characters(game_title)

		# Add the local game title as a hashtag
		hashtags += " #" + game_title

		# Add the hashtags to the "Diary Slim" dictionary
		self.dictionary["Entry"]["Diary Slim"]["Hashtags"] = hashtags

		# Add the hashtags to the Diary Slim text with two line breaks at the beginning
		self.dictionary["Entry"]["Diary Slim"]["Text"] += "\n\n" + self.dictionary["Entry"]["Diary Slim"]["Hashtags"]

		# Add the finished playing time to the Diary Slim "Time" key
		self.dictionary["Entry"]["Diary Slim"]["Time"] = self.dictionary["Entry"]["Times"]["Finished playing"]["Formats"]["HH:MM DD/MM/YYYY"]

		# Create the "Post text" dictionary
		self.dictionary["Entry"]["Diary Slim"]["Post text"] = {
			# The normal post text with hashtags
			"Normal": self.dictionary["Entry"]["Diary Slim"]["Time"] + ":\n" + \
			self.dictionary["Entry"]["Diary Slim"]["Text"]
		}

		# ---------- #

		# If the "Dates" key is inside the Diary Slim dictionary
		if "Dates" in self.dictionary["Entry"]["Diary Slim"]:
			# Then add the dates to the Diary Slim text
			self.dictionary["Entry"]["Diary Slim"]["Text"] += self.dictionary["Entry"]["Diary Slim"]["Dates"]

		# ---------- #

		# Run the root "Diary_Slim" class to define its variables
		self.Diary_Slim = self.Diary_Slim()

		# Create a shortcut to the finished playing date dictionary
		finished_playing_date = self.dictionary["Entry"]["Times"]["Finished playing"]

		# Create the memory date text using the "Create_Memory_Date_Text" method of the "Diary_Slim" class
		# In the format: [2025/01 - January/01 - Monday/12;00.png]
		self.dictionary["Entry"]["Diary Slim"]["Memory date text"] = self.Diary_Slim.Create_Memory_Date_Text(finished_playing_date)

		# Add the memory date text to the Diary Slim text with two line breaks in the beginning
		self.dictionary["Entry"]["Diary Slim"]["Text"] += "\n\n" + self.dictionary["Entry"]["Diary Slim"]["Memory date text"]

		# ---------- #

		# If there are states, add the texts to the Diary Slim text
		if self.dictionary["States"]["States"] != {}:
			# Define the local states text initially as two line breaks and the "States:" text, followed by another like break
			states_text = "\n\n" + self.Language.language_texts["states, title()"] + ":" + "\n"

			# Create a shortcut to the state "Texts" dictionary
			texts =	self.dictionary["States"]["Texts"]

			# List the state keys
			keys = list(texts.keys())

			# Iterate through the list of state keys
			for key in keys:
				# Add the state text in the user language to the local states text
				states_text += texts[key][self.language["Small"]]

				# If the key is not the last one
				if key != keys[-1]:
					# Add a line break to the local states text
					states_text += "\n"

			# Define the Diary Slim "States text" key as the local states text
			self.dictionary["Entry"]["Diary Slim"]["States text"] = states_text

			# Add the local states text to the Diary Slim text
			self.dictionary["Entry"]["Diary Slim"]["Text"] += states_text

		# ---------- #

		# Create a shortcut to the Diary Slim text
		diary_slim_text = self.dictionary["Entry"]["Diary Slim"]["Text"]

		# Remove the memory date text
		diary_slim_text = diary_slim_text.replace("\n\n" + self.dictionary["Entry"]["Diary Slim"]["Memory date text"], "")

		# Add the memory date text again at the end
		diary_slim_text += "\n\n" + \
		self.dictionary["Entry"]["Diary Slim"]["Memory date text"]

		# Update the root Diary Slim text to be the local one
		self.dictionary["Entry"]["Diary Slim"]["Text"] = diary_slim_text

		# Define the "With states and memory date" version of the post text 
		self.dictionary["Entry"]["Diary Slim"]["Post text"]["With states and memory date"] = self.dictionary["Entry"]["Diary Slim"]["Time"] + ":\n" + \
		self.dictionary["Entry"]["Diary Slim"]["Text"]

	def Remove_Hashtags(self, post_text):
		# Remove the two line breaks and the hashtags from the post text
		post_text = post_text.replace("\n\n" + self.dictionary["Entry"]["Diary Slim"]["Hashtags"], "")

		# Return the post text
		return post_text

	def Post_On_The_Social_Networks(self):
		# Define the local list of social networks
		social_networks = [
			"Twitter",
			"Bluesky",
			"Threads",
			"Facebook",
			"WhatsApp",
			"Instagram",
			"Facebook",
			"Discord"
		]

		# ---------- #

		# Define the gaming session cover text "the cover of the gaming session of the game"
		gaming_session_cover_text = self.language_texts["the_cover_of_the_gaming_session_of_the_game"]

		# Define the text template as the "I posted the text of the played game" text template
		text_template = self.language_texts["i_posted_the_text_of_the_played_game, type: template"] + "."

		# Format the text template with the gaming session cover text to create the posted text
		posted_text = text_template.format(gaming_session_cover_text)

		# Add the "I made a tweet on {}" text template to the posted text
		posted_text += "\n" + self.Language.language_texts["i_made_a_tweet_on_{}, type: template"] + "."

		# Format the posted text with the list of social networks
		posted_text = posted_text.format(*social_networks)

		# Create a shortcut to the Diary Slim text
		diary_slim_text = self.dictionary["Entry"]["Diary Slim"]["Text"]

		# Remove the memory date text
		diary_slim_text = diary_slim_text.replace("\n\n" + self.dictionary["Entry"]["Diary Slim"]["Memory date text"], "")

		# Add the "Posted on the social networks" text
		diary_slim_text += "\n\n" + \
		posted_text

		# Add the memory date text again with two line breaks in the beginning
		diary_slim_text += "\n\n" + \
		self.dictionary["Entry"]["Diary Slim"]["Memory date text"]

		# Update the root Diary Slim text to be the local one
		self.dictionary["Entry"]["Diary Slim"]["Text"] = diary_slim_text

		# ---------- #

		# Show a five dash space separator
		print()
		print(self.separators["5"])

		# Copy the finished playing time to the clipboard
		self.Text.Copy(self.dictionary["Entry"]["Diary Slim"]["Time"])

		# Define the text to use to ask the to press Enter when they finish rendering the gaming session cover on Photoshop
		input_text = self.Language.language_texts["press_enter_when_you_finish_rendering_{}_on_photoshop"]

		# Format it with the gaming session cover text
		input_text = input_text.format(gaming_session_cover_text)

		# If the "Testing" switch is False
		if self.switches["Testing"] == False:
			# Ask for the user input using the defined input text
			self.Input.Type(input_text)

		# If the "Testing" switch is True
		if self.switches["Testing"] == True:
			# Show the text
			print()
			print(input_text + ":")

		# ---------- #

		# Update the local social networks dictionary to add more lists and the "Dictionary"
		social_networks = {
			"List": [
				"Twitter",
				"Bluesky",
				"Threads",
				"Facebook",
				"WhatsApp",
				"Instagram",
				"Discord"
			],
			"Do not open": [
				"Instagram"
			],
			"Do not copy post text": [
				"Instagram"
			],
			"Use full post text": [
				"Discord"
			],
			"Without hashtags": [
				"WhatsApp",
				"Discord"
			],
			"Dictionary": {}
		}

		# Iterate through the local list of social networks to get their dictionaries from the root "social networks" dictionary
		for key in social_networks["List"]:
			social_networks["Dictionary"][key] = self.social_networks["Dictionary"][key]

		# Define a local social network number
		social_network_number = 1

		# Define a local total social networks number
		total_social_networks_number = len(social_networks["List"])

		# Iterate through the list of social networks
		for social_network in social_networks["List"]:
			# Show a five dash space separator
			print()
			print(self.separators["5"])

			# Show the "Social network number" text and the "[Current number]/[Total number]" numbers
			print()
			print(self.Language.language_texts["social_network_number"] + ":")
			print("\t" + "[" + str(social_network_number) + "/" + str(total_social_networks_number) + "]")

			# Show the "Social network" text and the social network name
			print()
			print(self.Language.language_texts["social_network"] + ":")
			print("\t" + social_network)

			# Show the "List of social networks" text
			print()
			print(self.Language.language_texts["list_of_social_networks"] + ":")

			# Define a local number
			number = 1

			# Iterate through the list of social networks
			for local_social_network in social_networks["List"]:
				# Define the text template as "{}. {}"
				text_template = "{}. {}"

				# If the local social network is the root one
				if local_social_network == social_network:
					# Change the text template to be "> {}. [{}]"
					text_template = "> {}. [{}]"

				# Format the text template with the local number and social network name
				text = text_template.format(str(number), local_social_network)

				# Show a tab and the text
				print("\t" + text)

				# Add one to the local number
				number += 1

			# Define the social networks dictionary to use in the "Open_Social_Network" sub-class imported from the "Social_Networks" module
			dictionary = {
				# The list of social networks to open
				"List": [
					social_network
				],

				# The custom browsers for some social networks
				"Custom browsers": {},

				# The input text for the social network
				"Input text": {},

				# Define the list of social networks to not open
				"Do not open": [],

				# Deactivate the first separator
				"States": {
					"First separator": False
				}
			}

			# If the social network is "WhatsApp"
			if social_network == "WhatsApp":
				# Define the custom browser for WhatsApp as "Google Chrome"
				dictionary["Custom browsers"][social_network] = "Google Chrome"

			# If the social network is not "WhatsApp"
			if social_network != "WhatsApp":
				# Remove the "Custom browsers" dictionary
				dictionary.pop("Custom browsers")

			# If the social network is inside the list of social networks to not open
			if social_network in social_networks["Do not open"]:
				# Add it to the "Do not open" list of the local dictionary
				dictionary["Do not open"].append(social_network)

			# ----- #

			# Create a local copy of the normal post text
			post_text = self.dictionary["Entry"]["Diary Slim"]["Post text"]["Normal"]

			# If the social network is inside the list of social networks that use the full post text
			if social_network in social_networks["Use full post text"]:
				# Then define the local post text as the "With states and memory date" version of the post text
				post_text = self.dictionary["Entry"]["Diary Slim"]["Post text"]["With states and memory date"]

			# If the social network is inside the list of social networks without hashtags
			if social_network in social_networks["Without hashtags"]:
				# Remove the hashtags from the post text
				post_text = self.Remove_Hashtags(post_text)

			# If the social network is "Discord"
			if social_network == "Discord":
				# Add the "@Updates" role to the post text
				post_text += "\n\n" + "<@&1172626527175848086>"

			# If the social network is not inside the list of social networks to not copy the post text
			if social_network not in social_networks["Do not copy post text"]:
				# Then copy the post text
				self.Text.Copy(post_text)

			# ----- #

			# Define the input text as to be about when the user finishes posting the [1] and [2] on the current social network
			input_text = self.Language.language_texts["press_enter_when_you_finish_posting_the_[1]_and_the_[2], type: long"]

			# Replace the "[1]" format string with the "status" text
			input_text = input_text.replace("[1]", self.Language.language_texts["status"])

			# Replace the "[2]" format string with the gaming session cover text
			input_text = input_text.replace("[2]", gaming_session_cover_text)

			# Define the input text for the social network inside the local social networks dictionary
			dictionary["Input text"] = input_text

			# ----- #

			# Open the current social network with its custom browser
			self.Open_Social_Network(dictionary)

			# ----- #

			# If the social network is "WhatsApp"
			if social_network == "WhatsApp":
				# Create a copy of the root Diary Slim post text
				post_text = self.dictionary["Entry"]["Diary Slim"]["Post text"]["Normal"]

				# Copy the Diary Slim post text with the hashtags to the clipboard
				self.Text.Copy(post_text)

				# Define the input text as "Press Enter when you finish sending the post text with the hashtags to the group on" [social network]
				input_text = self.Language.language_texts["press_enter_when_you_finish_sending_the_post_text_with_the_hashtags_to_the_group_on"] + " " + "[" + social_network + "]"

				# If the "Testing" switch is False
				if self.switches["Testing"] == False:
					# Ask for the user input after they finish sending the post text to the social network
					self.Input.Type(input_text)

				# If the "Testing" switch is True
				if self.switches["Testing"] == True:
					# Show the input text
					print()
					print(input_text + ":")

			# ----- #

			# Add one to the "social network number"
			social_network_number += 1

		# Show a five dash space separator
		print()
		print(self.separators["5"])
		print()

	def Write_On_Diary_Slim(self):
		# Define the "Write on Diary Slim" dictionary
		dictionary = {
			# The text to be written in the user language
			"Text": self.dictionary["Entry"]["Diary Slim"]["Text"],

			# The time to use to write the text
			"Time": self.dictionary["Entry"]["Times"]["Finished playing"]["Formats"]["HH:MM DD/MM/YYYY"],

			# Do not add the end dot
			"Add": {
				"Dot": False
			}
		}

		# Write the task text on Diary Slim using the "Write_On_Diary_Slim_Module" sub-class of the "Diary_Slim" class
		self.Diary_Slim.Write_On_Diary_Slim(dictionary)

	def Get_Game_Title(self, is_sub_game = False, sub_game = None, language = False, no_game_title = False):
		# Define the key to get the game title
		key = "Original"

		if "Romanized" in self.game["Titles"]:
			key = "Romanized"

		# If the "language" parameter is True
		if language == True:
			# Define the game title key as the "Language" one
			key = "Language"

		# Define the local game title variable
		game_title = self.game["Titles"][key]

		# If the "is sub-game" parameter is True
		# And there is a sub-game inside the game dictionary
		# And the sub-game is not the root game
		if (
			is_sub_game == True and
			"Sub-game" in self.game and
			self.game["Sub-game"]["Title"] != self.game["Title"]
		):
			# Define the key to get the sub-game title
			key = "Original"

			if "Romanized" in self.game["Titles"]:
				key = "Romanized"

			# If the "language" parameter is True
			if language == True:
				# Define the game title key as the "Language" one
				key = "Language"

			# If the sub-game parameter is None
			if sub_game == None:
				sub_game = self.game["Sub-game"]

			# Get the sub-game title using the key
			sub_game_title = sub_game["Titles"][key]

			# If the first two characters of the title are not a colon and a space
			if sub_game_title[0] + sub_game_title[1] != ": ":
				# Add a space
				game_title += " "

			# If the "no game title" parameter is True
			if no_game_title == True:
				# Reset the game title to an empty string
				game_title = ""

			# Add the sub-game title to the root game title
			game_title += sub_game_title

			# If the "no game title" parameter is True
			# And the first two characters of the game title is a colon and a space
			if (
				no_game_title == True and
				game_title[0] + game_title[1] == ": "
			):
				# Remove the colon and space
				game_title = game_title[2:]

		# Return the game title
		return game_title

	def Update_Statistic(self):
		# Define a local game dictionary
		game = {
			"Titles": {
				"Original": self.Get_Game_Title(),
				"Language": self.Get_Game_Title(language = True)
			}
		}

		# If there is a sub-game inside the game dictionary
		if "Sub-game" in self.game:
			# Create a sub-game titles dictionary and add it to the "Sub-item" key
			game["Titles"]["Sub-game"] = {
				"Original": self.Get_Game_Title(is_sub_game = True),
				"Original (no game title)": self.Get_Game_Title(is_sub_game = True, no_game_title = True),
				"Language": self.Get_Game_Title(is_sub_game = True, language = True)
			}

		# If the game contains sub-games
		if "Sub-games" in self.game:
			# Pass the "Items" dictionary to the local game dictionary
			game["Items"] = self.game["Sub-games"]["Items"]

		# Define the game type
		game_type = self.dictionary["Type"]["Type"][self.language["Small"]].lower()

		# Update the game statistics for the current year and month, passing the local game dictionary and the game type
		# And getting the statistics text back
		self.dictionary["Statistics text"] = GamePlayer.Update_Statistics(self, game, game_type)