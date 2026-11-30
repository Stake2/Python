# Register.py

# Import the root class
from Watch_History.Watch_History import Watch_History as Watch_History

# Import some useful modules
import importlib
from copy import deepcopy

class Register(Watch_History):
	def __init__(self, dictionary = {}):
		super().__init__()

		# Define the class dictionary as the parameter dictionary
		self.dictionary = dictionary

		# Update the "Entry" dictionary with additional structured data:
		# "Diary Slim": initializes empty fields for Diary Slim related text entries
		# "States": sets the initial state for social network posting as False
		self.dictionary["Entry"].update({
			"Diary Slim": {
				"Text": "",
				"Time": "",
				"Dates": {
					"Media": "",
					"Media item": ""
				},
				"Hashtags": ""
			}
		})

		# Define the media variable to make typing the media dictionary easier
		self.media = self.dictionary["Media"]

		# Check the media status
		self.Check_Media_Status()

		# If the user is re-watching the media and media item
		if self.media["States"]["Re-watching"] == False:
			# If the user completed the media or the media item
			if (
				self.media["States"]["Completed media"] == True or
				self.media["States"]["Completed media item"] == True
			):
				# Check the media and media item dates and the date files
				self.Check_Media_Dates()

		# Import some sub-classes
		self.Import_Sub_Classes()

		# Register the watched media (and episode) inside the "Watch History" database in the JSON format
		self.Register_In_JSON()

		# Create the entry file for the watched media (and episode)
		self.Create_Entry_File()

		# Create the entry files inside their corresponding year folders
		self.Add_Entry_File_To_Year_Folder()

		# Create the Diary Slim text for the watched media
		self.Define_Diary_Slim_Text()

		# If the "Defined title" key is not inside the root dictionary
		if "Defined title" not in self.dictionary:
			# Post about the watched media (and episode) on the social networks
			self.Post_On_The_Social_Networks()

		# Write the final Diary Slim text in the user's language on the Diary Slim
		self.Write_On_Diary_Slim()

		# Update the statistic about the media watched
		self.Update_Statistic()

		# If the "Defined title" key is not inside the root dictionary
		if "Defined title" not in self.dictionary:
			# Show information about the watched media (item)
			self.Show_Information()

		# Re-initiate the root class to update the files
		del self.folders

		super().__init__()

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

	def Register_In_JSON(self):
		# Create a shortcut to the plural form of the media type in English
		self.media_type = self.dictionary["Media type"]["Plural"]["en"]

		# ---------- #

		# Re-read the "Watched.json" file to retrieve the most up-to-date data
		self.dictionaries["Watched"] = self.JSON.To_Python(self.media["Item"]["Folders"]["Watched"]["entries"])

		# If the "Defined title" key is not inside the root dictionary
		if "Defined title" not in self.dictionary:
			# Re-read the "Entries.json" file to retrieve the most up-to-date data
			self.dictionaries["Entries"] = self.JSON.To_Python(self.folders["Watch History"]["Current year"]["Entries"])

		# Check if the "Dictionaries" key exists in the root dictionary
		if "Dictionaries" in self.dictionary:
			# Set the local "dictionaries" variable to the value inside the root dictionary
			self.dictionaries = self.dictionary["Dictionaries"]

			# If the "Watched" key exists, add it to the local dictionaries
			if "Watched" in self.dictionary:
				self.dictionaries["Watched"] = self.dictionary["Watched"]

		# ---------- #

		# Create a local list of dictionaries to update
		dictionaries_to_update = [
			self.dictionaries["Entries"],
			self.dictionaries["Media type"][self.media_type],
			self.dictionaries["Watched"]
		]

		# Increment the total count for entries, media type entries, and root media type entries
		for current_dict in dictionaries_to_update:
			current_dict["Numbers"]["Total"] += 1

			# If the "By media type" key exists, increment the count for the specific media type
			if "By media type" in current_dict["Numbers"]:
				current_dict["Numbers"]["By media type"][self.media_type] += 1

		# ---------- #

		# Define shortcuts for the total entries number and the entry times
		entries_number = self.dictionaries["Entries"]["Numbers"]["Total"]
		entry_time = self.dictionary["Entry"]["Times"]["Finished watching"]["Formats"]["HH:MM DD/MM/YYYY"]

		# Define the entry "Name" dictionary
		self.dictionary["Entry"]["Name"] = {}

		# Define the template for the entry name
		template = "{}. {} ({})"

		# Iterate through the list of small languages
		for language in self.languages["Small"]:
			# Get the language media type
			language_media_type = self.dictionary["Media type"]["Plural"][language]

			# Define the list of items to use to format the template
			items = [
				entries_number,
				language_media_type,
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

		# Create local copies of the media and media item titles to modify them
		media_titles = self.media["Titles"].copy()
		item_titles = self.media["Item"]["Titles"].copy()

		# Define a list of title dictionaries to remove specific keys
		titles = [
			media_titles,
			item_titles
		]

		# Remove specified keys from each title dictionary
		for current_dict in titles:
			# Remove the "Language" key
			current_dict.pop("Language")

			# If the "ja" (Japanese) key is inside the dictionary of titles
			# And the "Romanized" key is inside it too
			# (That means the original title is already the Japanese title, so we remove the key)
			if (
				"ja" in current_dict and
				"Romanized" in current_dict
			):
				current_dict.pop("ja")

			# Remove the "Sanitized" key
			current_dict.pop("Sanitized")

			# Define a local list of languages as a copy of the original list of small languages
			languages = deepcopy(self.languages["Small"])

			# Add the "ja" (Japanese) language
			languages.append("ja")

			# Remove language keys that match the original or romanized titles
			for language in languages:
				# If the language is inside the current dictionary
				if language in current_dict:
					# If the original title is the same as the current language title
					# Or the romanized title is present and it is the same as the current language title
					if (
						current_dict["Original"] == current_dict[language] or
						("Romanized" in current_dict and
						current_dict["Romanized"] == current_dict[language])
					):
						current_dict.pop(language)

		# ---------- #

		# Get the normal entry name from the dictionary
		self.entry_name = self.dictionary["Entry"]["Name"]["en"]["Normal"]

		# Add the "Entry" dictionary to the "Dictionary" dictionary
		self.dictionaries["Entries"]["Dictionary"][self.entry_name] = {
			"Watched media number": self.dictionaries["Entries"]["Numbers"]["Total"], # The number of the watched media, by year
			"Watched media number by media type": self.dictionaries["Media type"][self.media_type]["Numbers"]["Total"], # The number of the watched media by media type and by year
			"Media type": self.media_type, # The media type
			"Times": deepcopy(self.dictionary["Entry"]["Times"]), # The dictionary of the watched times, including the started and finished watching time and the duration between those two
			"Entry": self.dictionary["Entry"]["Name"]["en"]["Normal"], # The English name of the entry
			"Media titles": media_titles, # The dictionary of the media titles
			"Media item titles": item_titles, # The dictionary of the media item titles
			"Episode": { # The media episode dictionary
				"Number": 1, # The episode number (currently fixed at 1, will be changed later)
				"Titles": self.media["Episode"]["Titles"] # The episode titles
			}
		}

		# Create a shortcut to the entry dictionary
		self.entry_dictionary = self.dictionaries["Entries"]["Dictionary"][self.entry_name]

		# ---------- #

		# Remove the "Media item titles" key from the dictionary if:
		# 1. The media does not contain a media item list, OR
		# 2. The media item title is the same as the media title
		if (
			self.media["States"]["Has a list of media items"] == False or
			self.media["States"]["The media item is the root media"] == True
		):
			self.dictionaries["Entries"]["Dictionary"][self.entry_name].pop("Media item titles")

		# Remove the "Episode" key from the dictionary if:
		# 1. The media is non-series media, OR
		# 2. The media is a single unit
		if (
			self.media["States"]["Series media"] == False or
			self.media["States"]["Single unit"] == True
		):
			self.dictionaries["Entries"]["Dictionary"][self.entry_name].pop("Episode")

		# Define the episode number in the dictionary if:
		# 1. The media is a series
		# 2. The media is not a single unit
		# 3. The media is episodic
		if (
			self.media["States"]["Series media"] == True and
			self.media["States"]["Single unit"] == False and
			self.media["States"]["Episodic"] == True
		):
			self.dictionaries["Entries"]["Dictionary"][self.entry_name]["Episode"]["Number"] = self.media["Episode"]["Number"]

		# ---------- #

		# Define a list of time keys
		time_keys = [
			"Started watching",
			"Finished watching",
			"Finished watching (UTC)"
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

		# Define the "Watching session duration" as the "Text" key
		self.entry_dictionary["Times"]["Watching session duration"] = self.entry_dictionary["Times"]["Watching session duration"]["Text"]

		# ---------- #

		# Remove the "Number" key from the "Episode" dictionary if:
		# 1. The "Episode" dictionary exists
		# 2. The media is non-episodic
		if (
			"Episode" in self.dictionaries["Entries"]["Dictionary"][self.entry_name] and
			self.media["States"]["Episodic"] == False
		):
			self.dictionaries["Entries"]["Dictionary"][self.entry_name]["Episode"].pop("Number")

		# ---------- #

		# If the "ID" key exists in the "Episode" dictionary
		if "ID" in self.media["Episode"]:
			# Create the "Episode link" dictionary
			self.dictionaries["Entries"]["Dictionary"][self.entry_name]["Episode link"] = {
				"ID": self.media["Episode"]["ID"], # The ID of the episode
				"Link": self.media["Episode"]["Remote"]["Link"] # The remote link of the episode
			}

		# ---------- #

		# Add the "Comment" dictionary if it exists in the "Comment Writer" dictionary
		if "Comment" in self.dictionary["Comment Writer"]:
			self.dictionaries["Entries"]["Dictionary"][self.entry_name]["Comment"] = self.dictionary["Comment Writer"]["Comment"]

			# Create a shortcut to the "Comment" dictionary
			comment = self.dictionaries["Entries"]["Dictionary"][self.entry_name]["Comment"]

			# If the "Comment times" is in the comment dictionary
			if "Comment times" in comment:
				# Change the "Comment times" to just "Times", because the context is already the comment
				new_key = "Times"
				after_key = "Comment times"
				comment = self.JSON.Add_Key_After_Key(comment, {new_key: comment[after_key]}, after_key = after_key, remove_after_key = True)

			# If the "Comment link" is in the comment dictionary
			if "Comment link" in comment:
				# Change the "Comment link" to just "Link", because the context is already the comment
				new_key = "Link"
				after_key = "Comment link"
				comment = self.JSON.Add_Key_After_Key(comment, {new_key: comment[after_key]}, after_key = after_key, remove_after_key = True)

			# Update the root comment dictionary
			self.dictionaries["Entries"]["Dictionary"][self.entry_name]["Comment"] = comment

			# If the only comment key is "Times"
			# And the timezone time of the comment is the same as the finished watching timezone time
			if (
				comment.keys() == {"Times"} and
				comment["Times"]["Timezone"] == self.dictionary["Entry"]["Times"]["Finished watching"]
			):
				# Remove the comment dictionay
				self.dictionaries["Entries"]["Dictionary"][self.entry_name].pop("Comment")

		# ---------- #

		# Get the "States" dictionary with its states and state texts using the "Define_States_Dictionary" root method
		self.dictionary["States"] = self.Define_States_Dictionary(self.dictionary)

		# Add the "States" dictionary to the entry dictionary if it is not empty
		if self.dictionary["States"]["States"] != {}: # Check if the "States" dictionary is not empty
			self.dictionaries["Entries"]["Dictionary"][self.entry_name]["States"] = self.dictionary["States"]["States"]

		# ---------- #

		# Add the entry dictionary to the media type and watched entry dictionaries
		for current_dict in dictionaries_to_update:
			if current_dict is not self.dictionaries["Entries"]: # Ensure we do not update the "Entries" dictionary itself
				current_dict["Dictionary"][self.entry_name] = self.dictionaries["Entries"]["Dictionary"][self.entry_name].copy()

		# ---------- #

		# Get the "Comments" dictionary from the root "Comments.json" file
		comments = self.JSON.To_Python(self.folders["Comments"]["Comments"])

		# Get the number of comments for the current year from the "Comments.json" file
		self.dictionaries["Entries"]["Numbers"]["Comments"] = comments["Numbers"]["Years"][self.current_year["Number"]]

		# Get the number of comments for the current year and current media type from the "Comments.json" file
		self.dictionaries["Media type"][self.media_type]["Numbers"]["Comments"] = comments["Numbers"]["Type"][self.media_type]["Years"][self.current_year["Number"]]

		# If the comment "Write" state is True
		if self.dictionary["Comment Writer"]["States"]["Write"] == True:
			# Increment the number of comments of the media (item) "Watched" dictionary by one
			self.dictionaries["Watched"]["Numbers"]["Comments"] += 1

		# ---------- #

		# Update the "Entries.json" file with the current entries
		self.JSON.Edit(self.folders["Watch History"]["Current year"]["Entries"], self.dictionaries["Entries"])

		# Update the media type "Entries.json" file with the current media type entries
		self.JSON.Edit(self.dictionary["Media type"]["Folders"]["By media type"]["Entries"], self.dictionaries["Media type"][self.media_type])

		# Update the media "Watched.json" file with the current watched entries
		self.JSON.Edit(self.media["Item"]["Folders"]["Watched"]["entries"], self.dictionaries["Watched"])

		# ---------- #

		# Make a list of "Entry list.txt" files to add to
		files = [
			self.folders["Watch History"]["Current year"]["Entry list"],
			self.dictionary["Media type"]["Folders"]["By media type"]["Entry list"],
			self.media["Item"]["Folders"]["Watched"]["entry_list"]
		]

		# Iterate through those files
		for file in files:
			# Get the lines of the file
			lines = self.File.Contents(file)["Lines"]

			# If the entry name is not inside the text file, add it
			if self.entry_name not in lines:
				self.File.Edit(file, self.entry_name, "a")

	def Create_Entry_File(self):
		# This is a template for organizing the episode information in a text file
		# Each section contains placeholders that should be replaced with actual data
		# The structure includes details about the episode, media type, watching times and states
		# Optional values are indicated in parentheses

		# Watched media number:
		# [Watched media number]
		# 
		# Watched media number by media type:
		# [Watched media number by media type]
		# 
		# Media type:
		# [Media type]
		# 
		# Entry:
		# [Watched media number. Media type (Finished watching time)]
		#
		# Media titles:
		# [Media titles]
		# 
		# (
		# Media item titles:
		# [Item titles]
		# 
		# Episode titles:
		# [Episode titles]
		# )
		# 
		# When I started watching:
		# [Started watching time in local timezone]
		# 
		# When I finished watching:
		# [Finished watching time in the local timezone]
		# 
		# When I finished watching (UTC):
		# [Finished watching time in the UTC time]
		# 
		# Watching session duration:
		# [Watching session duration]
		# 
		# (
		# States:
		# [State texts]
		# )

		# ---------- #

		# Define the watched media folder, file name, and file by media type
		by_media_type_folder = self.dictionary["Media type"]["Folders"]["By media type"]["Files"]["root"]
		file_name = self.dictionary["Entry"]["Name"]["en"]["Sanitized"] + ".txt"
		file = by_media_type_folder + file_name

		# Create the watched media file inside the "By media type" folder
		self.File.Create(file)

		# ---------- #

		# Define the dictionary for the watched media texts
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

		# Define the entry file for the "Watched" folder of the media item folder
		watched_folder = self.media["Item"]["Folders"]["Watched"]["files"]["root"]
		file_name = self.dictionary["Entry"]["Name"][self.language["Small"]]["Sanitized"] + ".txt"
		file = watched_folder + file_name

		# Create the watched entry file
		self.File.Create(file)

		# Write the entry text in the user's language into the watched entry file
		self.File.Edit(file, self.dictionary["Entry"]["Text"][self.language["Small"]], "w")

	def Define_Titles(self, language_parameter, language, titles_dictionary):
		# Initialize a variable to hold the media (item) titles
		media_titles = []

		# Initialize the key to access the original media (item) title
		key = "Original"

		# Check if there is a romanized title available
		if "Romanized" in titles_dictionary:
			# If a romanized title exists, add the original title to the list of titles
			media_titles.append(titles_dictionary["Original"])

			# Update the key to access the romanized title for later use
			key = "Romanized"

		# If the title is not inside the list of titles
		if titles_dictionary[key] not in media_titles:
			# Add the original or romanized title to the list of titles
			media_titles.append(titles_dictionary[key])

		# Check if the language parameter is "General"
		# And if the language title is different from the original or romanized title
		if (
			language_parameter == "General" and
			titles_dictionary["Language"] != titles_dictionary[key]
		):
			# If the title is not inside the list of titles
			if titles_dictionary["Language"] not in media_titles:
				# Add the language title to the list of titles
				media_titles.append(titles_dictionary["Language"])

			# Iterate through the list of small languages
			for local_language in self.languages["Small"]:
				# Check if the local language exists in the titles dictionary
				# And if the title in that language is different from the language title
				# And if the title is not inside the list of titles
				if (
					local_language in titles_dictionary and
					titles_dictionary[local_language] != titles_dictionary["Language"] and
					titles_dictionary[local_language] not in media_titles
				):
					# Add the current local language title to the list of titles
					media_titles.append(titles_dictionary[local_language])

		# Check if the language parameter is not "General"
		# And if the specified language exists in the media (item) titles
		# And if the title is not inside the list of titles
		if (
			language_parameter != "General" and
			language in titles_dictionary and
			titles_dictionary[language] not in media_titles
		):
			# Add the language title to the list of titles
			media_titles.append(titles_dictionary[language])

		# Iterate through the list of titles
		for title_number, title in enumerate(media_titles):
			# If the length of the title is greater than one
			# And the first two characters of the title are a space and a colon
			if (
				len(title) > 1 and
				title[0] + title[1] == ": "
			):
				# Remove them and update the root title
				media_titles[title_number] = title[2:]

		# Return the list of titles
		return media_titles

	def Define_File_Text(self, language_parameter = None):
		# Check if a specific language parameter is provided
		if language_parameter != "General":
			language = language_parameter # Use the provided language parameter

		# If the language parameter is "General", use the user language
		if language_parameter == "General":
			language = self.language["Small"]

		# ---------- #

		# Define the list of entry text lines
		lines = [
			# Add the watched media number
			self.texts["watched_media_number"][language] + ":" + "\n" + str(self.dictionaries["Entries"]["Numbers"]["Total"]) + "\n",

			# Add the watched media number by media type
			self.texts["watched_media_number_by_media_type"][language] + ":" + "\n" + str(self.dictionaries["Media type"][self.media_type]["Numbers"]["Total"]) + "\n",

			# Add the media type
			self.texts["media_type"][language] + ":" + "\n" + self.dictionary["Media type"]["Plural"][language] + "\n",

			# Add the entry text and the entry name
			self.Language.texts["entry, title()"][language] + ":" + "\n" + self.dictionary["Entry"]["Name"]["en"]["Normal"] + "\n"
		]

		# ---------- #

		# Get the list of media titles
		media_titles = self.Define_Titles(language_parameter, language, self.media["Titles"])

		# Determine the appropriate media title text based on the list of media titles
		text = self.texts["media_title"][language]

		# If it has more than one title, use the plural text
		if len(media_titles) > 1:
			text = self.texts["media_titles"][language]

		# Add a newline and the "media title(s)" text
		lines.append(text + ":" + "\n" + "{}")

		# ---------- #

		# Add the item and episode titles lines if the media is a series
		if self.media["States"]["Series media"] == True:
			# Check if the media has a media item list and the media item is not the root media
			if (
				self.media["States"]["Has a list of media items"] == True and
				self.media["States"]["The media item is the root media"] == False
			):
				# Get the list of media item titles
				item_titles = self.Define_Titles(language_parameter, language, self.media["Item"]["Titles"])

				# Determine if we should use singular or plural based on the number of titles
				text = self.texts["media_item_title"][language]

				# If it has more than one title, use the plural text
				if len(item_titles) > 1:
					text = self.texts["media_item_titles"][language]

				# Add a newline and the "media title(s)" text
				lines.append(text + ":" + "\n" + "{}")

			# Check if the media is not a single unit
			if self.media["States"]["Single unit"] == False:
				# Determine the appropriate episode title text based on the language parameter
				text = self.texts["episode_titles"][language]

				if language_parameter != "General":
					text = self.texts["episode_title"][language]

				# Create a list to store unique episode titles
				titles = []

				# Iterate through the episode titles and add unique titles to the list
				for title in list(self.media["Episode"]["Titles"].values()):
					if title not in titles:
						titles.append(title)

				# Determine if we should use a singular or plural text based on the number of titles
				if len(titles) == 1:
					text = self.texts["episode_title"][language] # Singular text

				else:
					# Use plural only if the language parameter is "General"
					if language_parameter == "General":
						text = self.texts["episode_titles"][language] # Plural text

					else:
						text = self.texts["episode_title"][language] # Singular text for non-general

				# Add the "Episode title(s)" text to the list of lines
				lines.append(text + ":" + "\n" + "{}")

		# ---------- #

		# Add the "When I started watching" (local timezone) title and format string
		started_watching_text = self.texts["when_i_started_watching"][language] + ":" + "\n" + "{}"
		lines.append(started_watching_text)

		# Add the "When I finished watching" (local timezone) title and format string
		finished_watching_timezone_text = self.texts["when_i_finished_watching"][language] + ":" + "\n" + "{}"
		lines.append(finished_watching_timezone_text)

		# Add the "When I finished watching (UTC)" title and format string
		finished_watching_utc_text = self.texts["when_i_finished_watching"][language] + " (" + self.Date.texts["utc"][language] + ")" + ":" + "\n" + "{}"
		lines.append(finished_watching_utc_text)

		# Add the "Watching session duration" title and format string
		duration_text = self.texts["watching_session_duration"][language] + ":" + "\n" + "{}"
		lines.append(duration_text)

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

		# Initialize the list of items to hold all items for template formatting
		items = []

		# ---------- #

		# Now create the string with the media titles to add to the list of items
		titles = "\n".join(media_titles) + "\n"

		# Add the media titles to the list of items
		items.append(titles)

		# ---------- #

		# Check if the media is a series media
		if self.media["States"]["Series media"] == True:
			# Check if the media has a media item list and the media item is not the root media
			if (
				self.media["States"]["Has a list of media items"] == True and
				self.media["States"]["The media item is the root media"] == False
			):
				# Now create the string with the media item titles to add to the list of items
				titles = "\n".join(item_titles) + "\n"

				# Add the media item titles to the list of items
				items.append(titles)

			# Check if the media is not a single unit
			if self.media["States"]["Single unit"] == False:
				# Initialize the string to hold episode titles
				episode_titles = ""

				# If the language parameter is not "General", get the episode title in the specified language
				if language_parameter != "General":
					episode_title = self.media["Episode"]["Titles"][language]

					# If the episode title is empty, set a placeholder
					if episode_title == "":
						episode_title = "[" + self.Language.texts["empty, title()"][language] + "]"

					episode_titles = episode_title + "\n" # Add the episode title to the string

				# If the language parameter is "General", add titles for all languages
				if language_parameter == "General":
					for local_language in self.languages["Small"]:
						episode_title = self.media["Episode"]["Titles"][local_language]

						# If the episode title is empty, set a placeholder
						if episode_title == "":
							episode_title = "[" + self.Language.texts["empty, title()"][language] + "]"

						# Add the episode title if it is not already included
						if episode_title + "\n" not in episode_titles:
							episode_titles += episode_title + "\n"

				# Append the constructed episode titles to the list of items
				items.append(episode_titles)

		# ---------- #

		# Add the started watching time
		items.append(self.entry_dictionary["Times"]["Started watching"] + "\n")

		# Iterate over the relevant keys to obtain the times
		for time_key in ["Finished watching", "Finished watching (UTC)"]:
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
				# using the specified time key (e.g., "Finished watching"), timezone key (e.g., "UTC"),
				# and format (e.g., "YYYY-MM-DDTHH:MM:SSZ")
				time = self.dictionary["Entry"]["Times"][time_key][timezone_key]["DateTime"]["Formats"][format]

				# Append the times to the list of items
				items.append(time + "\n")

		# Add the watching session duration (the difference between the start and finished watching times)
		items.append(self.entry_dictionary["Times"]["Watching session duration"][language])

		# ---------- #

		# Define the language entry text by converting the list of lines to a single text block
		file_text = self.Text.From_List(lines)

		# Return the formatted text with the items, including the times
		return file_text.format(*items)

	def Add_Entry_File_To_Year_Folder(self):
		# Iterate through the list of small languages
		for small_language in self.languages["Small"]:
			# Create a shortcut to the folder
			folder = self.current_year["Folders"][small_language]["Watched media"]

			# Define the media type folder name
			media_type_folder = self.dictionary["Media type"]["Plural"][small_language]

			# Define and create the media type folder
			folder["Media type"] = {
				"root": folder["root"] + media_type_folder + "/"
			}

			self.Folder.Create(folder["Media type"]["root"])

			# Update the folder to be the media type folder
			folder = folder["Media type"]

			# Get the entry file name
			entry_file_name = self.dictionary["Entry"]["Name"][small_language]["Sanitized"]

			# Define and create the entry file
			folder["Entry file"] = folder["root"] + entry_file_name + ".txt"
			self.File.Create(folder["Entry file"])

			# Write the entry text in the current language inside the year entry file
			self.File.Edit(folder["Entry file"], self.dictionary["Entry"]["Text"][small_language], "w")

			# ---------- #

			# Create the "First of the Year" entry file
			if self.media["States"]["First media type entry in year"] == True:
				# Define the folder shortcut
				folder = self.current_year["Folders"][small_language]["Firsts of the year"]["Media"]

				# Define and create the "First of the Year" entry file
				folder["Entry file"] = folder["root"] + entry_file_name + ".txt"
				self.File.Create(folder["Entry file"])

				# Write the entry text by small_language inside the "First of the Year" entry file
				self.File.Edit(folder["Entry file"], self.dictionary["Entry"]["Text"][small_language], "w")

	def Check_Media_Status(self):
		# If the media is a series media (not a movie)
		if self.media["States"]["Series media"] == True:
			# Create a shortcut to the list of media item episode titles in the media language
			media_item_episodes = self.media["Item"]["Episodes"]["Titles"][self.media["Language"]]

			# If the media has a list of media items
			# And the episode title is the last one
			if (
				self.media["States"]["Has a list of media items"] == True and
				self.media["Episode"]["Title"] == media_item_episodes[-1]
			):
				# And the media is not a YouTube channel
				if self.media["States"]["Video"] == False:
					# If the media item is the last one
					if self.media["Item"]["Title"] == self.media["Items"]["List"][-1]:
						# Define the media as completed
						self.media["States"]["Completed media"] = True

					# If the media item is not the last one (the media is not completed)
					if self.media["Item"]["Title"] != self.media["Items"]["List"][-1]:
						# Get the next media item title
						next_media_item_title = self.media["Items"]["List"][self.media["Item"]["Number"] + 1]

						# Create a local copy of the root dictionary
						dictionary_copy = deepcopy(self.dictionary)

						# Update the keys of the next media item dictionary
						self.media["Item"]["Next"] = self.Define_Media_Item(dictionary_copy, media_item = next_media_item_title)["Media"]["Item"]

						# Update the current media item file to be the next one
						self.File.Edit(self.media["Items"]["Folders"]["current"], self.media["Item"]["Next"]["Title"], "w")

					# Add the "Status" key and "Completed" value to the end of the media item "Details" dictionary
					key_value = {
						"key": self.Language.language_texts["status, title()"],
						"value": self.Language.language_texts["completed, title()"]
					}

					self.media["Item"]["Details"] = self.JSON.Add_Key_After_Key(self.media["Item"]["Details"], key_value, add_to_end = True)

				# If the "Episode" key is inside the media item details
				# And the media item is a single unit
				if (
					self.Language.language_texts["episode, title()"] in self.media["Item"]["Details"] and
					self.media["States"]["Single unit"] == True
				):
					# Remove the "Episode" key
					self.media["Item"]["Details"].pop(self.Language.language_texts["episode, title()"])

				# Update the media item details file with the updated media item details dictionary
				self.File.Edit(self.media["Item"]["Folders"]["details"], self.Text.From_Dictionary(self.media["Item"]["Details"]), "w")

				# If the media is not a video channel
				# And the media item is not the last one on the list of media items
				if (
					self.media["States"]["Video"] == False and
					len(self.media["Items"]["List"]) != 1
				):
					# Define the media item as completed
					self.media["States"]["Completed media item"] = True

			# If the media has no media item list
			# And the episode title is the last one
			# And the media is not a video channel
			if (
				self.media["States"]["Has a list of media items"] == False and
				self.media["Episode"]["Title"] == media_item_episodes[-1] and
				self.media["States"]["Video"] == False
			):
				# Define the media as completed
				self.media["States"]["Completed media"] = True

			# If the media is not completed
			# And the current media item is not completed
			# And the total number of media item episodes is not one
			if (
				self.media["States"]["Completed media"] == False and
				self.media["States"]["Completed media item"] == False and
				len(media_item_episodes) != 1
			):
				# Try to get and define the next episode
				try:
					# Define the next episode
					self.media["Episode"]["Next"] = media_item_episodes[self.media["Episode"]["Number"]]

					# Define the current episode to be watched as the next one
					self.media["Item"]["Details"][self.Language.language_texts["episode, title()"]] = self.media["Episode"]["Next"]

					# Transform the media item "Details" dictionary into a text string
					text_to_write = self.Text.From_Dictionary(self.media["Item"]["Details"])

					# Update the media item "Details.txt" file with the updated media item "Details" dictionary
					self.File.Edit(self.media["Item"]["Folders"]["details"], text_to_write, "w")

				except IndexError:
					pass

		# If the media is not a series media (it is a movie)
		if self.media["States"]["Series media"] == False:
			# Define it as completed
			self.media["States"]["Completed media"] = True

		# If the media is completed, define its status as completed
		if self.media["States"]["Completed media"] == True:
			# If the media "Details" dictionary has a remote origin key
			# And the remote origin is YouTube
			if (
				self.Language.language_texts["remote_origin"] in self.media["Details"] and
				self.media["Details"][self.Language.language_texts["remote_origin"]] == "YouTube"
			):
				# Remove the remote origin key
				self.media["Details"].pop(self.Language.language_texts["remote_origin"])

			# Define the new status as "Completed"
			self.media["Status change"] = {
				"Old": self.media["Details"][self.Language.language_texts["status, title()"]],
				"New": self.Language.language_texts["completed, title()"]
			}

			# Update the status key in the media "Details" dictionary
			self.Change_Status(self.dictionary)

		# If the media is a series media (not a movie)
		# And the media item "Type" dictionary exists
		# And the media item is a movie
		if (
			self.media["States"]["Series media"] == True and
			"Type" in self.media["Item"] and
			self.media["Item"]["Type"][self.language["Small"]] == self.language_texts["movie"]
		):
			# Get the list of movies that are on the "Plan to watch" watching status
			movies_list = self.Get_Media_List(self.media_types["Movies"], self.texts["plan_to_watch, title()"]["en"])

			# Iterate through the list of movie titles
			for movie_title in movies_list:
				# If the media item title is inside the movie title
				if self.media["Item"]["Title"] in movie_title:
					# Define the movie prototype dictionary
					movie_dictionary = {
						"Media type": self.media_types["Movies"], # The "Movies" media type dictionary
						"Media": {
							"Title": movie_title # The movie title
						}
					}

					# Define the media dictionary for the defined movie
					movie_dictionary = self.Select_Media(movie_dictionary)

					# Create a shortcut to the comments folder of the media item
					comments_folder = self.media["Item"]["Folders"]["comments"]["root"]

					# Create a shortcut to the comments folder of the movie
					movie_comments_folder = movie_dictionary["Media"]["Item"]["Folders"]["comments"]["root"]

					# Copy the contents of the media comments folder to the movie comments folder
					self.Folder.Copy(comments_folder, movie_comments_folder)

					# Change the status of the movie to "Completed"
					self.Change_Status(movie_dictionary)

		# If the media is not a series media (it is a movie)
		if self.media["States"]["Series media"] == False:
			# Create a shortcut to the list of plural English media types
			media_types = self.media_types["Plural"]["en"]

			# Define the list of media types to remove
			remove_list = [
				"Movies",
				"Videos"
			]

			# Remove them
			for media_type in remove_list:
				media_types.remove(media_type)

			# Define the local list of series media
			series_media_list = {}

			# Define the list of statuses to use to get the media that has one of them
			statuses_list = [
				"On hold",
				"Watching",
				"Re-watching"
			]

			# Iterate through the local list of media types
			for plural_media_type in media_types:
				# Get the media type dictionary for the current media type
				media_type_dictionary = self.media_types[plural_media_type]

				# Get the list of media for the current media type that has one of the statuses in the list of statuses
				media_list = self.Get_Media_List(media_type_dictionary, statuses_list)

				# Iterate through the list of media
				for media_title in media_list:
					# Define the root folder as the root "Media information" folder of the current media type
					root_folder = media_type_dictionary["Folders"]["Media information"]["root"]

					# Define the media folder as the root folder plus the media title
					media_folder = root_folder + self.Sanitize_Title(media_title) + "/"

					# Define the media items folder as the media folder plus the plural subfolder of the media type
					media_items_folder = media_folder + media_type_dictionary["Subfolders"]["Plural"] + "/"

					# If the media items folder exists
					if self.Folder.Exists(media_items_folder) == True:
						# Define the media items file as the media items folder plus the plural subfolder of the media type
						media_items_file = media_items_folder + media_type_dictionary["Subfolders"]["Plural"] + ".txt"

						# Get the list of media of items
						media_items = self.File.Contents(media_items_file)["Lines"]

						# Iterate through the list of media of items
						for media_item_title in media_items:
							# Define the media item folder as the media items folder plus the media item title
							media_item_folder = media_items_folder + self.Sanitize_Title(media_item_title) + "/"

							# Define the media item "Details" file
							media_item_details_file = media_item_folder + self.Language.language_texts["details, title()"] + ".txt"

							# Get the media item details dictionary
							media_item_details = self.File.Dictionary(media_item_details_file)

							# Get the year of the root media item
							root_media_item_year = self.media["Item"]["Details"][self.Date.language_texts["year, title()"]]

							# Get the year of the local media item
							local_media_item_year = media_item_details[self.Date.language_texts["year, title()"]]

							# If the local media item title is equal to the root media item title (the one that was watched)
							# Or the root media item title split by a space and an opening parenthesis is inside the local media item title
							# And the year of the root media item (movie) is the same as the year of the local media item (non-movie)
							if (
								media_item_title == self.media["Item"]["Title"] or
								self.media["Item"]["Title"].split(" (")[0] in media_item_title and
								root_media_item_year == local_media_item_year
							):
								# Define the media prototype dictionary
								media_dictionary = {
									# The current media type dictionary (not "Movies" neither "Videos")
									"Media type": media_type_dictionary,
									"Media": {
										# The local media title
										"Title": media_title
									}
								}

								# Define the media dictionary for the local media
								media_dictionary = self.Select_Media(media_dictionary)

								# Define the media item as the current local media item
								media_dictionary["Media"]["Item"] = self.Define_Media_Item(deepcopy(media_dictionary), media_item = item_title)["Media"]["Item"]

								# Add the "Status" key and "Completed" value to the end of the media item "Details" dictionary
								key_value = {
									"key": self.Language.language_texts["status, title()"],
									"value": self.Language.language_texts["completed, title()"]
								}

								media_dictionary["Media"]["Item"]["Details"] = self.JSON.Add_Key_After_Key(media_dictionary["Media"]["Item"]["Details"], key_value, add_to_end = True)

								# Transform the media item "Details" dictionary into a text string
								text_to_write = self.Text.From_Dictionary(media_dictionary["Media"]["Item"]["Details"])

								# Update the media item "Details.txt" file with the updated media item "Details" dictionary
								self.File.Edit(media_dictionary["Media"]["Item"]["Folders"]["details"], text_to_write, "w")

	def Check_Media_Dates(self):
		# Define the "Finished watching time" text template
		template = self.language_texts["when_i_finished_watching"] + ":" + "\n" + \
		self.dictionary["Entry"]["Times"]["Finished watching"]["Formats"]["HH:MM DD/MM/YYYY"] + "\n" + \
		"\n" + \
		"{}" + ":" + "\n" + \
		"{}"

		# Gets the date that the user started and finished watching the media item and writes it into the media item dates file
		# If the user completed the media item
		if self.media["States"]["Completed media item"] == True:
			# Gets the item dates from the item dates file
			self.media["Item"]["dates"] = self.File.Dictionary(self.media["Item"]["Folders"]["dates"], next_line = True)

			# Define the key to use to find the started watching time
			key = self.language_texts["when_i_started_watching"]

			# Define the key as the finished watching time for single unit media items
			if self.media["States"]["Single unit"] == True:
				self.media["Item"]["dates"][key] = self.dictionary["Entry"]["Times"]["Finished watching"]["Formats"]["HH:MM DD/MM/YYYY"]

			# Transform the "Started watching" time into a date dictionary
			self.media["Item"]["Started watching"] = self.Date.From_String(self.media["Item"]["dates"][key], format = "%H:%M %d/%m/%Y")

			# Calculate the difference between the started and the finished watching times
			difference = self.Date.Difference(self.media["Item"]["Started watching"]["Object"], self.dictionary["Entry"]["Times"]["Finished watching"]["Object"])

			# Define the time spent watching using the started and finished watching times
			self.media["Item"]["Time spent watching"] = difference["Text"][self.language["Small"]]

			# If the first two strings are a comma and a space, remove them
			if self.media["Item"]["Time spent watching"][0] + self.media["Item"]["Time spent watching"][1] == ", ":
				self.media["Item"]["Time spent watching"] = self.media["Item"]["Time spent watching"][2:]

			# Create a shortcut to the media "the item" text in the user language
			the_item_text = self.media["Texts"]["the_item"][self.language["Small"]]

			# If the media item is not a single unit one
			# And the lowercase media item type is inside the list of "Plural secondary types"
			if (
				self.media["States"]["Single unit"] == False and
				self.media["Item"]["Type"]["en"].lower() in self.secondary_types["Plural secondary types"]
			):
				# Change the "the item" text to its plural version
				the_item_text = self.media["Texts"]["Item (plural)"]["The"][self.language["Small"]]

			# Define the list of items to use to format the template
			items = [
				# The "How long did it take me to finish" text plus the " the item" text
				# Example:
				# "How long did it take me to finish" + " the season"
				# "How long did it take me to finish" + " the specials" (in plural)
				self.language_texts["how_long_did_it_take_me_to_finish"] + " " + the_item_text,

				# The time spent watching
				self.media["Item"]["Time spent watching"]
			]

			# Format the time template with the list of items
			self.media["Item"]["Formatted datetime template"] = "\n\n" + template.format(*items)

			# Create a shortcut to the media item "Dates.txt" file
			dates_file = self.media["Item"]["Folders"]["dates"]

			# Get the file contents
			contents = self.File.Contents(dates_file)

			# Read the media item dates file
			self.media["Item"]["Finished watching text"] = contents["string"]

			# Add the time template to the item dates text
			self.media["Item"]["Finished watching text"] += self.media["Item"]["Formatted datetime template"]

			# Add the "the item" text to the "When I started watching" text
			self.media["Item"]["Finished watching text"] = self.media["Item"]["Finished watching text"].replace(self.language_texts["when_i_started_watching"] + ":", self.language_texts["when_i_started_watching"] + " " + the_item_text + ":")

			# Update the media "Dates.txt" file with the new "Finished watching text"
			self.File.Edit(self.media["Item"]["Folders"]["dates"], self.media["Item"]["Finished watching text"], "w")

			# Add the "Finished watching text" to the Diary Slim text if the media is not completed
			# And the media item is not a single unit one
			if (
				self.media["States"]["Completed media"] == False and
				self.media["States"]["Single unit"] == False
			):
				# Add two line breaks and the "Finished watching text" to the Diary Slim dates "Media item" key
				self.dictionary["Entry"]["Diary Slim"]["Dates"]["Media item"] = "\n\n" + self.media["Item"]["Finished watching text"]

		# Gets the date that the user started and finished watching the media and writes it to the media dates text file
		# If the user completed the media
		# Or the media item title is the same as the media title
		if (
			self.media["States"]["Completed media"] == True or
			self.media["States"]["The media item is the root media"] == True
		):
			# Gets the media dates from the media dates file
			self.media["dates"] = self.File.Dictionary(self.media["Folders"]["dates"], next_line = True)

			# Define the key to use to find the started watching time
			key = self.language_texts["when_i_started_watching"]

			# Transform started watching time into a date dictionary
			self.media["Started watching"] = self.Date.From_String(self.media["dates"][key], format = "%H:%M %d/%m/%Y")

			# Calculate the difference between the started and the finished watching times
			difference = self.Date.Difference(self.media["Started watching"]["Object"], self.dictionary["Entry"]["Times"]["Finished watching"]["Object"])

			# Define the time spent watching using the started and finished watching times
			self.media["Time spent watching"] = difference["Text"][self.language["Small"]]

			# If the first two strings are a comma and a space, remove them
			if self.media["Time spent watching"][0] + self.media["Time spent watching"][1] == ", ":
				self.media["Time spent watching"] = self.media["Time spent watching"][2:]

			# Create a shortcut to the "the container" text in the user language
			the_container_text = self.media["Texts"]["Container texts"]["The"]

			# Define the list of items to use to format the template
			items = [
				# The "How long did it take me to finish" text plus the " the container" text
				# Example:
				# "How long did it take me to finish" + " the anime"
				self.language_texts["how_long_did_it_take_me_to_finish"] + " " + the_container_text,

				# The time spent watching
				self.media["Time spent watching"]
			]

			# Format the time template with the list of items
			self.media["Formatted datetime template"] = "\n\n" + template.format(*items)

			# Create a shortcut to the media "Dates.txt" file
			dates_file = self.media["Folders"]["dates"]

			# Get the file contents
			contents = self.File.Contents(dates_file)

			# Get the lines of the file
			lines = contents["Lines"]

			# If the number of lines is more than two
			if len(lines) > 2:
				# While the number of lines is more than two
				while len(lines) > 2:
					# Remove the lines beyond the second line to remove the "finished watching" and "duration" lines
					# This is to keep only the "started watching" time and to add the new "finished watching" and "duration" lines
					lines.pop(2)

				# Update the "String" key to be a text version of the list of lines
				contents["String"] = self.Text.From_List(lines)

			# Define the "Finished watching text" as the text string of the file
			self.media["Finished watching text"] = contents["String"]

			# Add the time template to the media dates text
			self.media["Finished watching text"] += self.media["Formatted datetime template"]

			# Add the "the container" text to the finished watching text
			self.media["Finished watching text"] = self.media["Finished watching text"].replace(self.language_texts["when_i_started_watching"] + ":", self.language_texts["when_i_started_watching"] + " " + the_container_text + ":")

			# Update the media "Dates.txt" file with the new "Finished watching text"
			self.File.Edit(self.media["Folders"]["dates"], self.media["Finished watching text"], "w")

			# Add two line breaks and the "Finished watching text" to the Diary Slim dates "Media" key
			self.dictionary["Entry"]["Diary Slim"]["Dates"]["Media"] += "\n\n" + self.media["Finished watching text"]

	def Define_Media_Title(self, language = False):
		# If the media is a series media (it is not a movie)
		if self.media["States"]["Series media"] == True:
			# Define the key to get the media title
			key = "Original"

			if "Romanized" in self.media["Titles"]:
				key = "Romanized"

			# Get the media title using the key
			media_title = self.media["Titles"][key]

		# If the media is not a series media (it is a movie)
		if self.media["States"]["Series media"] == False:
			# Define the media key as "Original"
			media_key = "Original"

			# If the "Romanized" key is inside the media "Titles" dictionary
			if "Romanized" in self.media["Titles"]:
				# Define it as the media key
				media_key = "Romanized"

			# Get the media title using the media key and define it as the episode title
			# (Split it to get only the movie title, and not the additional information about the movie, like the year and distributor)
			media_title = self.media["Episode"]["Titles"][media_key].split("(")[0]

			# If the "language" parameter is True
			if language == True:
				# Define the media title as the media title in the user language, plus the additional information about the movie (year and distributor)
				media_title = self.media["Titles"][self.media["Language"]] + " (" + self.media["Episode"]["Titles"]["Original"].split("(")[1]

		# Return the media title
		return media_title

	def Define_Diary_Slim_Text(self):
		# Define the text template as "I just finished watching {}"
		template = self.language_texts["i_just_finished_watching_{}"]

		# If the user is re-watching the media (item)
		if self.media["States"]["Re-watching"] == True:
			# Replaced the "watching" text with the "re-watching [number of times]" text
			# 
			# Examples:
			# I just finished re-watching one time
			# I just finished re-watching two times
			watching = self.language_texts["watching, infinitive"]
			re_watching = self.language_texts["re_watching, infinitive"] + " " + self.media["Episode"]["Re-watching"]["Texts"]["Times"][self.language["Small"]]

			template = template.replace(watching, re_watching)

		# ---------- #

		# If the media is a series media (not a movie)
		if self.media["States"]["Series media"] == True:
			# Add quotes and another format character to the text template
			template += ' "{}"'

			# Define the "this text" as the "this" text in the masculine gender
			this_text = self.Language.language_texts["genders, type: dictionary, masculine"]["this"]

			# Define the unit text as the media cover text in the user language
			unit_text = self.media["Texts"]["unit"][self.language["Small"]]

			# If the media item is a single unit one
			if self.media["States"]["Single unit"] == True:
				# Define the unit text as the media item type text in the user language
				unit_text = self.media["Item"]["Type"][self.language["Small"]].lower()

			# Define the text as the "of the" text in the default gender, in the user language
			of_the_text = self.dictionary["Media type"]["Genders"][self.language["Small"]]["of_the"]

			# If the media type is not "Series", define the text as the masculine "of the" text
			# (The default gender for "Series" media is feminine)
			if self.dictionary["Media type"]["Plural"]["en"] != "Series":
				of_the_text = self.media_types["Genders"][self.language["Small"]]["masculine"]["of_the"]

			# Define the watched item text as the "this text" plus the "unit text" plus the "of the" text
			watched_item_text = this_text + " " + unit_text + " " + of_the_text

			# ----- #

			# If the media item is not a single unit one
			# And the media is not a video channel
			if (
				self.media["States"]["Single unit"] == False and
				self.media["States"]["Video"] == False
			):
				# Create a shortcut to the list of titles
				titles = self.media["Item"]["Episodes"]["Titles"][self.media["Language"]]

				# Replace the "this" text with "the first" text if the episode is the first one
				if self.media["Episode"]["Title"] == titles[0]:
					watched_item_text = watched_item_text.replace(this_text, self.Language.language_texts["the_first, masculine"])

				# Replace the "this" text with "the last" text if the episode is the last one
				# Or the number of titles is only one
				# (Normally this would mean that the media item is a single unit one, I have never seen a media item (season) that has only one episode, it rarely happens)
				if (
					self.media["Episode"]["Title"] == titles[-1] or
					len(titles) == 1
				):
					# Replace the "this" text with "the last" text if the episode is the last one
					watched_item_text = watched_item_text.replace(this_text, self.Language.language_texts["the_last, masculine"])

			# ----- #

			# If the "Movie" text is inside the media episode title in the user language
			if "Movie" in self.media["Episode"]["Titles"][self.media["Language"]]:
				# Replace the "episode" text with the "movie" text
				watched_item_text = watched_item_text.replace(self.language_texts["episode"], self.language_texts["movie"])

			# ----- #

			# Create a shortcut to the "of the" text template
			of_the_text_template = self.Language.language_texts["of_the_{}"]

			# If the media item is not a single unit one
			if self.media["States"]["Single unit"] == False:
				# If the media has a list of media items
				if self.media["States"]["Has a list of media items"] == True:
					# Create a shortcut to the lowercase season text
					season_text = self.language_texts["season, title()"].lower()

					# Create a local texts dictionary
					texts = {
						"First": {},
						"Last": {}
					}

					# Iterate through the keys and dictionaries inside the local texts dictionary
					for text, dictionary in texts.items():
						# Iterate through the list of genders
						for gender in ["masculine", "feminine"]:
							# Define the text key with the text and gender
							# 
							# Examples:
							# "first, masculine"
							# "first, feminine"
							text_key = text.lower() + ", " + gender

							# Get the text using the gendered text key and add a space at the end
							gendered_text = self.Language.language_texts[text_key] + " "

							# Add the gendered text to the dictionary
							dictionary[gender.title()] = gendered_text

					# If the media item is not the root media
					if self.media["States"]["The media item is the root media"] == False:
						# If the media is not a video channel
						if self.media["States"]["Video"] == False:
							# Define the default media item addon and position key as empty strings
							media_item_addon = ""
							position_key = ""

							# If the media item is the first one
							if self.media["Item"]["Title"] == self.media["Items"]["List"][0]:
								# Change the position key to be "First"
								position_key = "First"

							# If the media item is the last one
							if self.media["Item"]["Title"] == self.media["Items"]["List"][-1]:
								# Change the position key to be "Last"
								position_key = "Last"

							# If the position key is not empty
							if position_key != "":
								# Define the media item addon as the feminine text in the position key
								media_item_addon = texts[position_key]["Feminine"]

							# Format the "of the" text template to add the media item addon and the "season" text
							of_the_text = of_the_text_template.format(media_item_addon + season_text)

							# Create a shortcut to the unit text
							unit_text = self.media["Texts"]["unit"][self.language["Small"]]

							# Add the "of the" text to the right of the unit ("episode") text
							watched_item_text = watched_item_text.replace(unit_text, unit_text + " {}".format(of_the_text))

							# Define the media item title
							media_item_title = self.Define_Title(self.media["Item"]["Titles"])

							# Create a shortcut to the uppercase " Season" text
							uppercase_season_text = " " + self.language_texts["season, title()"]

							# If the uppercase " Season" text is not inside the media item title
							if uppercase_season_text not in media_item_title:
								# Add quotes around the media item title
								media_item_title = '"' + media_item_title + '"'

							# Add the media item title after the "of the" text
							watched_item_text = watched_item_text.replace(of_the_text, of_the_text + " " + media_item_title)

							# If the " Season" text is inside the media item title
							if uppercase_season_text in media_item_title:
								# Remove the lowercase season text
								watched_item_text = watched_item_text.replace(" " + season_text.lower(), "")

						# Remove the media title with space in the media item if it exists
						if self.media["Title"] + " " in self.media["Item"]:
							watched_item_text = watched_item_text.replace(self.media["Title"] + " ", "")

					# If the media item is the root media
					# And the media item is the first one
					if (
						self.media["States"]["The media item is the root media"] == True and
						self.media["Item"]["Title"] == self.media["Items"]["List"][0]
					):
						# Create the media item "Texts" dictionary if it does not exist
						if "Texts" not in self.media["Item"]:
							self.media["Item"]["Texts"] = {
								# Create the "Item" dictionary
								"Item": {}
							}

						# Define the text gender to use as "feminine"
						gender = "Feminine"

						# ----- #

						# Define the text initially as "the " in the defined gender
						text = self.Language.language_texts["the, " + gender.lower()] + " "

						# Add the "first" (gendered) and "season" texts
						text += texts["First"][gender] + season_text

						# Add the "the first" text to the "Item" texts dictionary
						self.media["Item"]["Texts"]["Item"]["The first"] = text

						# ----- #

						# Define the text as "first season"
						text = texts["First"][gender] + season_text

						# Format the "of the" text template with the text defined above
						text = of_the_text_template.format(text)

						# Add the "of the first" text to the "Item" texts dictionary
						self.media["Item"]["Texts"]["Item"]["Of the first"] = text

						# ----- #

						# Add the "of the first season" text to the right of the unit ("episode") text
						# 
						# Example:
						# "this episode of the first season"
						watched_item_text = watched_item_text.replace(unit_text, unit_text + " " + text)

				# If the "Dubbing" dictionary is present inside the "Episode" dictionary
				if "Dubbing" in self.media["Episode"]:
					# Add the dubbing text to the text template
					template += self.media["Episode"]["Dubbing"]["Text"]

				# Create a shortcut to the "Container texts" dictionary
				container_texts = self.media["Texts"]["Container texts"]

				# Add the container (media type or "YouTube channel" text for the "Videos" media type) to the watched item text
				watched_item_text += " " + container_texts["Container"]

			# Define the "Diary Slim" text as the template formatted with the "watched item text" and the media title by language
			self.dictionary["Entry"]["Diary Slim"]["Text"] = template.format(watched_item_text, self.media["Titles"]["Language"])

		# ---------- #

		# If the media is a movie (not a series media)
		# Only add the "this" text and the media type "movie" text in user language
		if self.media["States"]["Series media"] == False:
			# Create a shortcut to the "this" text
			this_text = self.dictionary["Media type"]["Genders"][self.language["Small"]]["this"]

			# Create a shortcut to the media type text
			media_type_text = self.dictionary["Media type"]["Singular"][self.language["Small"]].lower()

			# Add the two to define the Diary Slim text
			self.dictionary["Entry"]["Diary Slim"]["Text"] = template.format(this_text + " " + media_type_text)

		# ---------- #

		# Define a local language as the media language
		language = self.media["Language"]

		# If the media language is not the user language
		if self.media["Language"] != self.language["Small"]:
			# Change the local language to the user language
			language = self.language["Small"]

		# ---------- #

		# Get the media or user language episode title
		episode_title = self.media["Episode"]["Titles"][language]

		# If the length of the title is greater than one
		# And the first two characters of the title are a space and a colon
		if (
			len(episode_title) > 1 and
			episode_title[0] + episode_title[1] == ": "
		):
			# Remove them
			episode_title = episode_title[2:]

		# Add a colon, a line break, and the episode title to the Diary Slim text
		self.dictionary["Entry"]["Diary Slim"]["Text"] += ":\n" + episode_title

		# ---------- #

		# If the media is not a series media (it is a movie)
		if self.media["States"]["Series media"] == False:
			# Add additional details about the movie that are present inside the parentheses of the original movie title
			self.dictionary["Entry"]["Diary Slim"]["Text"] += " (" + self.media["Episode"]["Titles"]["Original"].split("(")[1]

		# ---------- #

		# If the user is re-watching the media (item)
		if self.media["States"]["Re-watching"] == True:
			# Add the number text of re-watched times in the user language
			self.dictionary["Entry"]["Diary Slim"]["Text"] += self.media["Episode"]["Re-watching"]["Texts"]["Number"][self.language["Small"]]

		# ---------- #

		# If the "Remote" dictionary is inside the "Episode" dictionary
		# And there is a link inside the "Remote" dictionary
		if (
			"Remote" in self.media["Episode"] and
			"Link" in self.media["Episode"]["Remote"]
		):
			# Define the link text as "Watch it here:" and a line break
			link_text = self.language_texts["watch_it_here"] + ":" + "\n"

			# Add the link
			link_text += self.media["Episode"]["Remote"]["Link"]

			# Add the episode remote link to the Diary Slim text with two line breaks at the beginning
			self.dictionary["Entry"]["Diary Slim"]["Text"] += "\n\n" + link_text

		# ---------- #

		# Define the first hashtags to add to the Diary Slim text
		hashtags = "#Stake2 #Brasil #Watch_History"

		# If the "Remote" dictionary is inside the "Episode" dictionary
		# And the remote origin is "YouTube"
		if (
			"Remote" in self.media["Episode"] and
			self.media["Episode"]["Remote"]["Title"] == "YouTube"
		):
			# Add the "YouTube" hashtag
			hashtags += " #YouTube"

		# Create a shortcut to the plural media type in the user language
		plural_media_type = self.dictionary["Media type"]["Plural"][self.language["Small"]]

		# Remove accents from the plural media type using the "Remove_Accents" method of the "Text" utility class
		plural_media_type = self.Text.Remove_Accents(plural_media_type)

		# Add the media type as a hashtag
		hashtags += " #" + plural_media_type

		# Get the media title
		media_title = self.Define_Media_Title()

		# Remove accents from the media title using the "Remove_Accents" method of the "Text" utility class
		media_title = self.Text.Remove_Accents(media_title)

		# Remove spaces
		media_title = media_title.replace(" ", "")

		# Remove special characters
		media_title = self.Text.Remove_Special_Characters(media_title)

		# Add the local media title as a hashtag
		hashtags += " #" + media_title

		# Add the hashtags to the "Diary Slim" dictionary
		self.dictionary["Entry"]["Diary Slim"]["Hashtags"] = hashtags

		# Add the hashtags to the Diary Slim text with two line breaks at the beginning
		self.dictionary["Entry"]["Diary Slim"]["Text"] += "\n\n" + self.dictionary["Entry"]["Diary Slim"]["Hashtags"]

		# Add the finished watching time to the Diary Slim "Time" key
		self.dictionary["Entry"]["Diary Slim"]["Time"] = self.dictionary["Entry"]["Times"]["Finished watching"]["Formats"]["HH:MM DD/MM/YYYY"]

		# Create the "Post text" dictionary
		self.dictionary["Entry"]["Diary Slim"]["Post text"] = {
			# The normal post text with hashtags
			"Normal": self.dictionary["Entry"]["Diary Slim"]["Time"] + ":\n" + \
			self.dictionary["Entry"]["Diary Slim"]["Text"]
		}

		# ---------- #

		# If the "Media" dates key is inside the "Dates" dictionary is not an empty string
		if self.dictionary["Entry"]["Diary Slim"]["Dates"]["Media"] != "":
			# Add the media dates
			self.dictionary["Entry"]["Diary Slim"]["Text"] += self.dictionary["Entry"]["Diary Slim"]["Dates"]["Media"]

			# Add the hashtags again
			self.dictionary["Entry"]["Diary Slim"]["Text"] += "\n\n" + self.dictionary["Entry"]["Diary Slim"]["Hashtags"]

		# ---------- #

		# Import the "Diary_Slim" module
		module = importlib.import_module("." + "Diary_Slim", "Diary_Slim")

		# Get the class object
		self.Diary_Slim = getattr(module, "Diary_Slim")

		# Run the "Diary_Slim" class to define its variables
		self.Diary_Slim = self.Diary_Slim()

		# Create a shortcut to the finished watching date dictionary
		finished_watching_date = self.dictionary["Entry"]["Times"]["Finished watching"]

		# Create the memory date text using the "Create_Memory_Date_Text" method of the "Diary_Slim" class
		# In the format: [2025/01 - January/01 - Monday/12;00.png]
		self.dictionary["Entry"]["Diary Slim"]["Memory date text"] = self.Diary_Slim.Create_Memory_Date_Text(finished_watching_date)

		# Add the memory date text to the Diary Slim text with two line breaks in the beginning
		self.dictionary["Entry"]["Diary Slim"]["Text"] += "\n\n" + self.dictionary["Entry"]["Diary Slim"]["Memory date text"]

		# ---------- #

		# If there are states, add the state texts to the Diary Slim text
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

		# Define the local media cover text to be used as "The episode cover"
		media_cover_text = self.language_texts["the_episode_cover"]

		# If the media is not a series media (it is a movie)
		if self.media["States"]["Series media"] == False:
			# Replace the "episode" text in the media cover text with the "movie" text
			media_cover_text = media_cover_text.replace(self.language_texts["episode"], self.language_texts["movie"])

		# If the media is a video channel
		if self.media["States"]["Video"] == True:
			# Replace the "episode" text in the media cover text with the "video" text
			media_cover_text = media_cover_text.replace(self.language_texts["episode"], self.Language.language_texts["video, title()"].lower())

		# Define the text template as the "I posted the watched text" text template
		text_template = self.language_texts["i_posted_the_watched_text, type: template"] + "."

		# Format the text template with the media cover text to create the posted text
		posted_text = text_template.format(media_cover_text)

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

		# Copy the finished watching time to the clipboard
		self.Text.Copy(self.dictionary["Entry"]["Diary Slim"]["Time"])

		# Define the text to use to ask the to press Enter when they finish rendering the media cover on Photoshop
		input_text = self.Language.language_texts["press_enter_when_you_finish_rendering_{}_on_photoshop"]

		# Format it with the media cover text
		input_text = input_text.format(media_cover_text)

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

			# Replace the "[2]" format string with the media cover text
			input_text = input_text.replace("[2]", media_cover_text)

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
			"Time": self.dictionary["Entry"]["Diary Slim"]["Time"],

			# Do not add the end dot
			"Add": {
				"Dot": False
			}
		}

		# Write the task text on Diary Slim using the "Write_On_Diary_Slim_Module" sub-class of the "Diary_Slim" class
		self.Diary_Slim.Write_On_Diary_Slim(dictionary)

	def Get_The_Media_Title(self, is_media_item = False, media_item = None, language = False, no_media_title = False):
		# Define the key to get the media title
		key = "Original"

		# If the "Romanized" key is inside the media "Titles" dictionary
		if "Romanized" in self.media["Titles"]:
			# Define it as the key
			key = "Romanized"

		# If the "language" parameter is True
		if language == True:
			# Define the media title key as the "Language" one
			key = "Language"

		# Define the local media title variable
		media_title = self.media["Titles"][key]

		# If the "is media item" parameter is True
		# And there is a media item inside the media dictionary
		# And the media item is not the root media
		if (
			is_media_item == True and
			"Item" in self.media and
			self.media["States"]["The media item is the root media"] == False
		):
			# If the media item parameter is None
			if media_item == None:
				media_item = self.media["Item"]

			# Define the key to get the media item title
			key = "Original"

			if "Romanized" in media_item["Titles"]:
				key = "Romanized"

			# If the "language" parameter is True
			if language == True:
				# Define the media title key as the "Language" one
				key = "Language"

			# Get the media item title using the key
			media_item_title = media_item["Titles"][key]

			# If the media item title is not inside the media title
			if media_item_title not in media_title:
				# If the first two characters of the title are not a colon and a space
				if media_item_title[0] + media_item_title[1] != ": ":
					# Add a space
					media_title += " "

				# If the "no media title" parameter is True
				if no_media_title == True:
					# Reset the media title to an empty string
					media_title = ""

				# Add the media item title to the root media title
				media_title += media_item_title

			# If the "no media title" parameter is True
			# And the first two characters of the media title are a colon and a space
			if (
				no_media_title == True and
				media_title[0] + media_title[1] == ": "
			):
				# Remove the colon and space
				media_title = media_title[2:]

		# Return the media title
		return media_title

	def Update_Statistic(self):
		# Define a local media dictionary
		media = {
			"Titles": {
				"Original": self.Get_The_Media_Title(),
				"Language": self.Get_The_Media_Title(language = True)
			}
		}

		# Copy the "texts" dictionary of the root media dictionary to the local one
		media["Texts"] = self.media["Texts"]

		# If there is a media item inside the media dictionary
		if "Item" in self.media:
			# Copy the "Item" dictionary of the root media dictionary to the local one
			media["Item"] = self.media["Item"]

			# Create a media item titles dictionary and add it to the "Item" key
			media["Titles"]["Item"] = {
				"Original": self.Get_The_Media_Title(is_media_item = True),
				"Original (no media title)": self.Get_The_Media_Title(is_media_item = True, no_media_title = True),
				"Language": self.Get_The_Media_Title(is_media_item = True, language = True)
			}

		# If the media contains media items
		if "Items" in self.media:
			# Add the root media "Items" dictionary to the local media dictionary
			media["Items"] = self.media["Items"]

		# Define the media type dictionary
		media_type = {
			"Plural": self.media_type,
			"The": self.media["Texts"]["Container texts"]["The"]
		}

		# Update the media statistics for the current year and month, passing the local media dictionary and the media type
		# And getting the statistics text back
		self.dictionary["Statistics text"] = Watch_History.Update_Statistics(self, self.dictionary, media, media_type)

	def Show_Information(self):
		# Define the default header text as an empty string
		self.dictionary["Header text"] = ""

		# If the "Completed media" state is True
		# (The user finished watching the media)
		if self.media["States"]["Completed media"] == True:
			# Define the text as the selected "this container" text
			text = self.media["Texts"]["Selected container texts"]["This"]

			# Update the header text to be the "You finished watching [this container]:" text
			# 
			# Examples:
			# You finished watching this anime:
			# You finished watching this cartoon:
			# You finished watching this series:
			# You finished watching this movie:
			# You finished watching this YouTube channel: (although YouTube channels are never finished because they rarely stop posting videos)
			self.dictionary["Header text"] = self.language_texts["you_finished_watching"] + " " + text + ":"

		# If the user is re-watching the media (item)
		if self.media["States"]["Re-watching"] == True:
			# Replace the "watching" text with the "re-watching" text inside the header text
			self.dictionary["Header text"] = self.dictionary["Header text"].replace(self.language_texts["watching, infinitive"], self.language_texts["re_watching, infinitive"])

		# Show information about the media
		self.Show_Media_Information(self.dictionary)