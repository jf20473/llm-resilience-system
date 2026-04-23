from fastapi import UploadFile
import pdfplumber
from feature_extraction import TextScanner, FeedbackGenerator
from score_algorithm import get_score_algorithmic


"""
A dictionary containing all file types that may be inputted into the system.
"""
possible_filetypes = {
    ".txt" : "Text",
    ".pdf" : "PDF",
    ".java" : "Java",
    ".py" : "Python",
}

""" Scores the assignment on its LLM-resilience.

:param filetexts: contains the text of each file uploaded
:type filetexts: list
:param filetypes: contains the types of each file uploaded
:type filetypes: list
:param filenames: contains the name of each file uploaded
:type filenames: list
:returns: numerical score of LLM-resilience from 1-99, and its accompanying feedback
:rtype: int, str
"""
def score_assignment(filetexts, filetypes, filenames):

    # originally set score and feedback to nullish values
    score = -1
    feedback = ""

    textScanner = TextScanner()

    # separate all files
    textScanner.label_files(filenames, filetypes, filetexts)

    src_texts = []
    src_types = []

    spec_texts = []

    # get the content of each specification file into a list
    for name in textScanner.breakdown["spec_files"]:
        spec_texts.append(filetexts[filenames.index(name)])
    
    # get the content of each source file into a list
    for name in textScanner.breakdown["source_files"]:
        src_texts.append(filetexts[filenames.index(name)])
        src_types.append(filetypes[filenames.index(name)])

    # check if there are any incomplete specifications or if there is a note to mislead the LLM
    for text in spec_texts:
        if textScanner.unfinishedSpec(text) or textScanner.usesRecordings(text):
            score = 99
            feedback = "Not all information is available to LLM, so it is unlikely to be able to solve the problem without user understanding this additional info. "
            break
        elif textScanner.checkGroupWork(text):
            score = 99
            feedback = "This is a group project, which trivially requires all members to understand their role and assignments to ask an LLM to complete their part. "
            break        
        elif textScanner.check_for_mislead(text):
            score = 99
            feedback = "There is text to mislead an LLM, which greatly increases LLM-resilience. "
            break
    

    # get rid of the comments from all source files and store them separately
    comments = []
    stripped_texts = []
    for i in range(len(src_texts)):
        c, t = textScanner.extractComments(src_texts[i],src_types[i])
        for c_ in c:
            comments.append(c_)
        stripped_texts.append(t)

    # check all comments for incomplete specifications or if they incorporate group work, or if there is a message to mislead LLM
    for text in comments:
        if textScanner.unfinishedSpec(text) or textScanner.usesRecordings(text):
            score = 99
            feedback = "Not all information is available to LLM, so it is unlikely to be able to solve the problem without user understanding this additional info. "
            break
        elif textScanner.checkGroupWork(text):
            score = 99
            feedback = "This is a group project, which trivially requires all members to understand their role and assignments to ask an LLM to complete their part. "
            break        
        elif textScanner.check_for_mislead(text):
            score = 99
            feedback = "There is text to mislead an LLM, which greatly increases LLM-resilience. "
            break


    # combine all text together

    all_text = spec_texts + comments 

    num_l, num_s, num_a = 0,0,0

    # get the number of each restrictions
    for text in all_text:
        l, s, a = textScanner.check_restrictions(text)
        num_l += l 
        num_a += a 
        num_s += s
    
    methods_todo = 0
    methods= 0

    # use the code without comments to find the number of methods
    for i in range(len(src_texts)):
        c, t = textScanner.countNumOfMethods(src_texts[i],src_types[i])
        methods_todo += c 
        methods += t
    
    # get % of each type of language
    num_j = 0
    num_p = 0

    for lan in src_types:
        if lan == "Java":
            num_j += 1
        else:
            num_p += 1
    
    # create vector for assignment
    to_score = [num_l, num_a, num_s, len(src_types), methods, 0 if methods == 0 else methods_todo/methods, 0 if num_p + num_j == 0 else num_j / (num_j + num_p),  0 if num_p + num_j == 0 else num_p / (num_j + num_p),0]

    # send the vector to the feedback bot even if it isn't sent to score

    feedbackGen = FeedbackGenerator()
    feedback += feedbackGen.get_feedback(to_score)

    # score vector if required

    if score == -1 and feedback != "":
        score = get_score_algorithmic(to_score)
    
    return score, feedback
        
    



""" Gets the text of a PDF file

Adapted from pdfplumber documentation
https://pypi.org/project/pdfplumber/

:param file: the file to get the text from
:type file: SpooledTemporaryFile
:returns: text from the file
:rtype: str
"""
def get_pdf_text(file):
    
    file.seek(0)

    # extract the text and add it to the string with a newline
    with pdfplumber.open(file) as pdf:
        text = ""
        for p in pdf.pages:
            text += p.extract_text() + "\n"

    return text

""" Gets the text of a text file

:param file: the file to get the text from
:type file: SpooledTemporaryFile
:returns: text from the file
:rtype: str
"""
def get_txt_text(file):

    file.seek(0)

    text = file.read()

    return text

""" Gets the text of a program (Python or Java) source file

:param file: the file to get the text from
:type file: SpooledTemporaryFile
:returns: text from the file
:rtype: str
"""
def get_src_txt(file):

    return get_txt_text(file).decode('ASCII')

""" Gets the text of any file

:param file: the file to get the text from
:type file: SpooledTemporaryFile
:param f_type: the type of the file
:type f_type: str
:returns: text from the file
:rtype: str
"""
def get_text(file, f_type):
    if f_type == "Text":
        return get_txt_text(file)
    elif f_type == "PDF":
        return get_pdf_text(file)
    elif f_type == "Python" or f_type == "Java":
        return get_src_txt(file)

""" Gets the text of all files

:param files: the files to get the text from
:type files: list[SpooledTemporaryFile]
:returns: all texts from the file
:rtype: list[str]
"""
def get_all_texts(files, types):

    num = len(files)
    result = []

    # get the text from each file and append to the list
    for i in range(num):
        result.append(get_text(files[i], types[i]))
    
    return result




############################################################## MAIN METHOD ##############################################################################


"""Analyses the assignment to get a score

:param file_arr: all files uploaded
:type files: list
:returns: score for the assignment as well as feedback justifying the score
:rtype: int, str
"""
def analyse_files(file_arr):
    # This is the main method in the backend that will produce both feedback and a score for the file as a tuple.

    # get all file names
    filenames = [f.filename for f in file_arr]

    # get all file types
    filetypes = [possible_filetypes[n[n.rfind("."):]] for n in filenames]

    #this gets all of the file pointers into an actual SpooledTemporaryFile
    files = [f.file for f in file_arr]

    filetexts = get_all_texts(files, filetypes)


    score, feedback= score_assignment(filetexts, filetypes, filenames)


    return score, feedback