from fastapi import FastAPI, UploadFile
import backend
from fastapi.responses import HTMLResponse

"""Adapted from FastAPI Documentation
https://fastapi.tiangolo.com/tutorial/
https://fastapi.tiangolo.com/tutorial/request-files/#uploadfile-with-additional-metadata
https://fastapi.tiangolo.com/reference/uploadfile/#fastapi.UploadFile--example
"""

app = FastAPI()

""" Presents the page that has the score and feedback.

:returns: A HTMLResponse where the content is the score and feedback page.
:rtype: HTMLResponse
"""
@app.post("/uploadfiles/")
async def create_upload_files(files: list[UploadFile]):
    score, feedback = backend.analyse_files(files)
    content = f"""
<!DOCTYPE html>
<html>
    <head>
    </head>
    <body style="background-color:#181818; font-family: Monaco, Consolas, 'Courier New', monospace; font-size: 32px;">
    <div style="text-align: right;"><button style="color:#8f8f8f;vertical-align: -50px; margin-right: 100px; background: transparent; border: none !important; font-size: 32px; font-family: Monaco, Consolas, 'Courier New', monospace;">docs..</button></div>
    <div style="display:flex;justify-content: center;align-items: center; height: 600px;">
        <ul style="list-style-type: none; padding: 0; margin: 0;">
            <li style="color:#8f8f8f; margin-bottom: 25px;">Results</li>
            <li style="color: #83ff7a;font-size:62px; margin-bottom: 25px;">Score = {score}</li>
            <li style="color: #83ff7a;font-size:32px; margin-bottom: 25px; max-width: 1000px;">{feedback}</li>
        </ul>
    </div>
    </body>
</html>
"""
    return HTMLResponse(content=content)


""" Presents the home page for the software.

File upload button is adapted from https://www.w3tutorials.net/blog/styling-an-input-type-file-button/#google_vignette
Script is adapted from the first answer to https://stackoverflow.com/questions/6171013/javascript-get-number-of-files-and-their-filenames-from-file-input-element-with

:returns: A HTMLResponse with the webpage described by HTML in the method
:rtype: HTMLResponse
"""
@app.get("/")
async def main():
    content="""
<!DOCTYPE html>
<html>
    <head>
    </head>
    <body style="background-color:#181818; font-family: Monaco, Consolas, 'Courier New', monospace; font-size: 40px;">
    <div style="display:flex;justify-content: center;align-items: center; height: 900px;">
        <ul style="list-style-type: none; padding: 0; margin: 0;">
            <li style="color:#8f8f8f; margin-bottom: 25px;">Joe Ferris</li>
            <li style="color: #83ff7a;font-size:80px; margin-bottom: 25px;">Third Year LLM Resilience Project</li>
            <li style="color: #185114; margin-bottom: 25px;">Use this webpage to gain an LLM-resilience score for your problem.</li>
            <li style="color: #185114; margin-bottom: 25px;">After all specification, source, and additional files have been </li>
            <li style="color: #185114; margin-bottom: 25px;">submitted. The system scans for features that reduce the chance of</li>
            <li style="color: #185114; margin-bottom: 25px;">a modern LLM being able to solve your problem without help.</li>
            <li style="color: #185114; margin-bottom: 25px;">The system presents you with a score that represents resilience to</li>
            <li style="color: #185114; margin-bottom: 25px;">of a modern LLM solving your problem, as well as reasoning.</li>
            <li style="color: #185114; margin-bottom: 25px;">To use this system, click upload, and once files appear click submit!</li>
            <li><form style="color: #83ff7a;" action="/uploadfiles/" enctype="multipart/form-data" method="post">
                <input id="file-upld" style="position: absolute; width: 1px; height: 1px; padding:0; margin:-1px; overflow:hidden; clip: rect(0,0,0,0);border:0" name="files" type="file" multiple>
                <label for="file-upld" id="file-upld-btn" style="display: inline-block; background-color: #181818; color: #83ff7a; font-size: 32px;">Upload &nbsp|</label>
                <input type="submit" style="background: transparent; border: none !important; color: #83ff7a; font-size: 32px; font-family: Monaco, Consolas, 'Courier New', monospace;">
            </form>
            </li>
            <li id="show-files" style="color:#185114;font-size:22px;margin-top:25px"></li>
        </ul>
    </div>
    <div style="text-align:left; font-size: 25px;vertical-align:bottom; color:#8f8f8f; margin-left:150px; margin-top: 35px; margin-bottom: 55px;">supports pdf, txt, py, java</div>
    <div style="text-align:left; font-size: 20px; vertical-align: bottom; color: dimgray; margin-left: 200px; margin-bottom: 25px;">Disclaimer: This software was developed for an undergraduate academic project. </div>
    <div style="text-align:left; font-size: 20px; vertical-align: bottom; color: dimgray; margin-left: 200px; margin-bottom: 25px;">All outputs are LLM-resilience estimates based on observed features and should not be treated</div>
    <div style="text-align:left; font-size: 20px; vertical-align: bottom; color: dimgray; margin-left: 200px; margin-bottom: 25px;">as a guarantee. The project used LLMs as a black box tool and is not affiliated </div>
    <div style="text-align:left; font-size: 20px; vertical-align: bottom; color: dimgray; margin-left: 200px; margin-bottom: 25px;">with or endorsed by any AI provider. Results may not generalise across models, versions, or contexts.</div>



    <script>
    const file_list = document.getElementById('show-files');
    const file_input = document.getElementById('file-upld');

    file_input.addEventListener('change', () => {
        var list = ""
        for (let file of file_input.files){
            list = list + file.name + " ";
        };
        file_list.innerText = list;
    });

    </script>
    </body>
</html>
"""

    return HTMLResponse(content=content)
