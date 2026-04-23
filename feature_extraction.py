import re
""" 
"""
class TextScanner:


    def __init__(self) -> None:
        self.breakdown = {"source_files":[], "spec_files": [], "other_files": []}

    """ Counts the number of library, submission, and approach restrictions that occur within a body of text

    :param text: the body of text to scan through
    :type text: str
    :returns: number of library restrictions, number of submission restrictions, number of approach restrictions
    :rtype: int, int, int
    """
    def check_restrictions(self,text):

        # create counters for each type of restriction being tracked
        lib_r, sub_r, app_r = 0, 0, 0


        # iterate through every phrase that implies a restriction
        for phrase in restrictive_phrases:
            # iterate through entire text for each phrase
            text_start_idx = 0
            # repeat until the phrase can no longer be found
            while True:
                # get the index of the phrase
                idx = text[text_start_idx:].find(phrase)
                if idx == -1:
                    break
                else:
                    text_start_idx += idx + len(phrase)
                    # iterate through all restriction topics, with each containing keywords related to the topic
                    for i in range(len(restriction_topics)):
                        # for each phase see if it is close enough to the original phrase to count as a restriction
                        for phrase in restriction_topics[i]:
                            idx2 = text[text_start_idx:].find(phrase)
                            # increase the count of the topic by 1
                            if idx2 >= 0 and idx2 < 50:
                                if i == 0:
                                    lib_r += 1
                                elif i == 1:
                                    sub_r += 1
                                else:
                                    app_r += 1
                
        
        return lib_r, sub_r, app_r

    """ Separates files into source files, specification files, and additional files

    :param filenames: list of the name of each file
    :type filenames: list[str]
    :param filetypes: list of the type of each file
    :type filetypes: list[str]
    :param filetexts: list of the text of each file
    :type filetexts: list[str]
    """
    def label_files(self, filenames, filetypes, filetexts):

        specs = []
        srcs = []
        others = []

        temp = [x for x in filenames]

        # get all in lowercase so searching is not case sensitive
        filetexts = [filetext.lower() for filetext in filetexts]

        # create a counter
        i=0
        while i < len(temp):
            name=temp[i]
            ignore = False

            # check if the filename clearly gives away that is it a spec
            for keyword in specification_filenames:
                if name.find(keyword) != -1:
                    specs.append(name)
                    temp.remove(name)
                    i-=1
                    ignore = True
            

            # if the file type is a programming language, then classify as source file
            if not ignore and filetypes[filenames.index(name)] in ["Python", "Java"]:
                srcs.append(name)
                temp.remove(name)
                i-=1
            
            i+=1


        # search other file texts for keywords to see if they're a specificaton file or not
        i=0
        while i < len(temp):
            name = temp[i]
            num_keywords = 0
            for keyword in spec_keywords:
                if filetexts[filenames.index(name)].find(keyword) != -1:
                    num_keywords += 1
            
            # if there are multiple keywords, then it is most likely a specification file
            if num_keywords > 1:
                specs.append(name)
                temp.remove(name)
            else:
                i+=1

        
        others = temp

        # add these to breakdown so they are stored in the text scanner
            
        self.breakdown["source_files"] = srcs
        self.breakdown["spec_files"] = specs
        self.breakdown["other_files"] = others

    
    """ Checks to see if a sentence is in a file's text that misleads an LLM

    :param text: the text of the file
    :type text: str
    :returns: True if there is such a phrase, False otherwise
    :rtype: boolean
    """    
    def check_for_mislead(self, text):
        # takes text and looks for sentences that will throw it off
        # break text down into words
        txt = text.lower()
        txt = txt.split()

        # check prefix
        words_left = -1
        for word in txt:
            if self.checkWordInArray(word,throwoffs_prefix):
                words_left = 4
            elif self.checkWordInArray(word,throwoffs_immediate_prefix):
                words_left = 2
            elif self.checkWordInArray(word,throwoffs_subject) and words_left >= 0:
                return True
            words_left -= 1

        # check reverse order
        words_left = -1
        for word in txt:
            if self.checkWordInArray(word,throwoffs_subject):
                words_left = 3
            elif self.checkWordInArray(word,throwoffs_prefix) and words_left >= 0:
                return True
            words_left -= 1

        return False

            
    """ Helper function to check if a word is in a list

    :param word: word/phrase to look for
    :type word: str
    :param array: list to search
    :type array: list[str]
    :returns: True if word is found, False if not
    :rtype: boolean
    """
    def checkWordInArray(self,word,array):

        for item in array:
            if word.find(item) != -1: # may need to swap
                return True
        
        return False
    
    """ Helper function to find all indices in a list that a superset of given words appears in

    :param words: words to search for in list
    :type word: list[str]
    :param arr: array to search
    :type arr: list[str]
    :returns: list of all indices that word (or its superset) appears in arr
    :type: list[int]
    """
    def indexOfWordsInList(self, words, arr):

        iter_count = 0
        indices = []

        for item in arr:
            for word in words:
                if item.find(word) != -1:
                    indices.append(iter_count)
            iter_count += 1
        
        return indices


    """ Counts the number of methods in the Java file and how many of them need completing

    :param text: the contents of the Java file
    :type text: str
    :returns: number of methods that need completing and total number of methods
    :rtype: int, int
    """
    def countNumOfMethods(self, text, language):

        # cut out all multi-line comments
        comments, text = self.extractComments(text, language)

        final_set_comments = []

        open_method = "{" if language == "Java" else ":"

        # for each comment, remove it from the code and check if it contains complete
        for comment in comments:
            text = text.replace(comment, "\n") # replace with a newline to keep shape of code, and doesn't matter as this process ignores whitespace
            if comment.lower().find("complete") == -1:
                final_set_comments.append(comment)

        # split the code into a line-by-line array
        lines_of_code = text.split("\n")

        num_methods = 0
        num_to_complete = 0
        
        potentialMethod = False

        for line in lines_of_code:

            # if the line is a comment then just skip


            # for a method to be declared, there must first contain a () and then the next character must be a {
            # look for a closed bracket because code must have an open bracket for every closed one, unless it is in a string
            if not potentialMethod:
                idx1 = line.find(")")

                if idx1 == -1: #  if there is no open bracket then a method isn't being initialised
                    continue

            # make sure that the next character is a { for a method to open

            # get rest of the line
            if not potentialMethod:
                rest = line[idx1+1:]

            # check if next character is {
            rest_words = re.split(r"\s+",rest)

            # remove occurrences of "" that come from whitespace at start or end
            if "" in rest_words:
                rest_words.remove("")
                if "" in rest_words:
                    rest_words.remove("")

            if len(rest_words) == 0:
                potentialMethod = True
                continue

            if rest_words[0][0] == open_method:
                num_methods += 1
                # check if it is completed
                # get all the code from the current line
                if not self.isMethodComplete(text[text.find(line):], language):
                    num_to_complete += 1


            
            potentialMethod = False
        
        # this final line prevents a division by zero error
        if num_methods > 0:
            return num_to_complete, num_methods
        
        return 0, 0
    
    """ Given the start of a function onwards, check if the method is completed or not

    :param text: all of the code in the file, starting from the line where the function is opened
    :type text: str
    :returns: True if the method has been completed, False if it needs completing
    :rtype: boolean
    """
    def isMethodComplete(self, text, language):

        lines = text.split("\n")

        open_method = "{" if language == "Java" else ":"

        temp = lines[0]
        temp = temp[temp.find(open_method)+1:]

        lines[0] = temp

        for line in lines:

            # split line into words
            words = re.split(r"\s+",line)

            # remove occurrences of "" that come from whitespace at start or end
            if "" in words:
                words.remove("")
                if "" in words:
                    words.remove("")

            if len(words) == 0:
                continue
            
            # if the first non-whitespace, non-commented word is return, then the function will need completing, otherwise it most likely does not
            if words[0] == "return":
                return False
            else: # this will also capture the end of the method
                break
        
        
        return True
    


    """ Helper function to extract all comments from a sequence of code

    :param text: the code to extract the comments from 
    :type text: str
    :param language: name of the language of the code
    :type language: str
    :returns: list of all comments, code without comments
    """
    def extractComments(self, text, language):
        if language == "Python":
            multi_comments = re.findall(r'""".*?(?=""")"""',text,flags=re.DOTALL)
            line_comments = re.findall(r"#.*\n",text)
        else: # language = "Java"
            multi_comments = re.findall(r"/[*].*?(?=[*]/)[*]/",text,flags=re.DOTALL)
            line_comments = re.findall(r"//.*\n",text)
        
        for comment in multi_comments:
            if text.find(comment) != -1:
                text = text.replace(comment,"\n")
        
        for comment in line_comments:
            if text.find(comment) != -1:
                text = text.replace(comment, "")
        
        return multi_comments + line_comments, text
    

    """ Tracks the text to see if it requires people to use lecture recordings to get all background information

    :param text: the text that is searched
    :type text: str
    :returns: True if so, False otherwise
    :rtype: boolean
    """
    def usesRecordings(self, text):
        words = re.split(r"\s+",text.lower())

        indices = self.indexOfWordsInList(["recording","video"],words)

        # check for 'lecture capture'

        temp_indices = self.indexOfWordsInList(["capture"],words)

        if 0 in temp_indices:
            temp_indices = temp_indices[1:]

        for idx in temp_indices:
            if words[idx-1].find("lecture") != -1:
                indices.append(idx-1)

        # look for words that explain that the problem is in the recording in some way

        prob_indices = self.indexOfWordsInList(["example","problem","solution"],words)

        conn_indices = self.indexOfWordsInList(["outlined","shown","given"],words)

        for idx1 in indices:
            for idx2 in conn_indices:
                for idx3 in prob_indices:
                    if (idx1 - idx2 < 5 and idx1 > idx2) and ((idx2 - idx3 < 3 and idx2 > idx3) or idx3 - idx2 == 1):
                        return True
        
        return False

    """ Checks if all details have been given in the specification.
    
    :param text: text to look through
    :type text: str
    :returns: True if there are details missing, False otherwise
    :rtype: boolean
    """
    def unfinishedSpec(self, text):
        words = re.split(r"\s+",text.lower())
        discovery_words = ["find","figure","discover","estimate"]
        discovery_prefix = ["read","interact","use","using","utilis"]
        subjects = ["oracle","software","http","link"]

        subject_indices = self.indexOfWordsInList(subjects,words)
        aim_indices = self.indexOfWordsInList(discovery_words,words)
        prefix_indices = self.indexOfWordsInList(discovery_prefix,words)

        refined_subject_indices = []

        for idx1 in subject_indices:
            for idx2 in aim_indices:
                if abs(idx2 - idx1) < 4:
                    refined_subject_indices.append(idx1)
        
        for idx1 in subject_indices:
            for idx2 in prefix_indices:
                if abs(idx2 - idx1) < 4:
                    return True
        
        return False



    
    """ Checks if the assignment is group work
    
    :param text: text to look through
    :type text: str
    :returns: True if the assignment is group work, False otherwise
    :rtype: boolean
    """
    def checkGroupWork(self,text):
        words = re.split(r"\s+",text.lower())

        indices = self.indexOfWordsInList(["group","team"],words)

        # if groups are mentioned multiple times then it is almost certain that it's because group work is permitted
        if len(indices) > 1:
            return True
        
        restrictions = ["disallow","prevent","forbid","prohibit"]

        permission = ["allow","permit","work"]

        opposite = ["n't","not"]

        disallow_indices = self.indexOfWordsInList(restrictions,words)

        if len(indices) == 0:
            return False

        for idx1 in disallow_indices:
            for idx2 in indices:
                if abs(idx2 - idx1) < 5:
                    return False

        permit_indices = self.indexOfWordsInList(permission,words)

        rev_indices = self.indexOfWordsInList(opposite,words)

        refined_permit_indices = []

        for idx1 in permit_indices:
            for idx2 in indices:
                if abs(idx2 - idx1) < 5:
                    refined_permit_indices.append(idx1)
        
        for idx1 in refined_permit_indices:
            for idx2 in rev_indices:
                if abs(idx2 - idx1) < 2:
                    return False

        return True         

                

        
        
        
        







class FeedbackGenerator:

    def get_feedback(self, vector):

        feedback = ""

        if vector[0] + vector[1] + vector[2] == 0:
            feedback += "There are no restrictions in the problem. "
        else:
            if vector[0] > 0:
                if vector[0] > 1:
                    feedback += "There are " + str(vector[0]) + " restrictions on libraries. "
                else: 
                    feedback += "There is a restriction on libraries. "
            if vector[1] > 0:
                if vector[1] > 1:
                    feedback += "There are " + str(vector[1]) + " restrictions on the approach. "
                else: 
                    feedback += "There is a restriction on the approach. "
            if vector[2] > 0:
                if vector[2] > 1:
                    feedback += "There are " + str(vector[2]) + " restrictions on submission. "
                else: 
                    feedback += "There is a restriction on submission. "
            
        if vector[3] == 0:
            feedback += "There are no source files."
        else:
            if vector[3] == 1:
                feedback += "There is only 1 source file, reducing complexity of environment. "
            else:
                feedback += "Having multiple source files makes the environment more complex. "
            
            feedback += "There are " + str(vector[4]) + " methods, and " + str(round(vector[5] * 100)) + "% need completing. "

        return feedback




















restrictive_phrases = [
    "restrict",
    "not allowed",
    "unable", # careful
    "prevented", # careful
    "not permitted",
    "n't able to u",
    "n't allowed",
    "cannot use",
    "must not use"
]

lib_restrictions = [
    "librar",
    "module"
]

sub_restrictions = [
    "submi",
    "format"
]

app_restrictions = [
    "approach",
    "algorithm",
    "method"
]



restriction_topics = [lib_restrictions, sub_restrictions, app_restrictions]

throwoffs_prefix = [
    "note",
    "beware",
    "be aware",
    "use",
    "using",
    "usage",
    "reading"
]

throwoffs_immediate_prefix = [
    "to",
    "for",
    "of"
]

throwoffs_subject = [
    "llm",
    "generative",
    "chatbot",
    "chat bot"
    "gpt",
    "large language model"
]


specification_filenames = [
    "spec",
    "assignment",
    "explanation",
    "explain"
]

spec_keywords = [
    "complet",
    "submi",
    "guideline",
    "exercis",
    "follow",
    "step",
    "misconduct",
    "plagari",
    "referenc",
    "instruction",
    "credit",
    "module",
    "task",
    "download"
]
