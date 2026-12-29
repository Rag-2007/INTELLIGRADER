"""Small helpers for document processing and external API calls."""

import time

import fitz
import openai
from googleapiclient.discovery import build
from openai.error import RateLimitError, ServiceUnavailableError
from pptx import Presentation
from repositories import relation, studentdb, teacherdb

MODEL_NAME = "openai/gpt-oss-20b"


def student_login(roll_number, password):
    return studentdb.search(roll_number, password)


def teacher_login(teacher_id, password):
    return teacherdb.search_login(teacher_id, password)


def register_student(roll_number, password):
    if studentdb.search_roll(roll_number):
        return False
    studentdb.add_val(roll_number, password)
    return True


def register_teacher(teacher_id, password, department):
    if teacherdb.search(teacher_id):
        return False
    teacherdb.add_val(teacher_id, password, department)
    return True


def student_rolls():
    return studentdb.fetch_rolls()


def student_results(roll_number):
    return relation.search_relation(roll_number)


def save_grade_response(teacher_id, department, roll_number, response_text):
    lines = response_text.split("\n")
    marks = lines[0]
    suggestions = "".join(lines[1:])
    relation.add_relation(teacher_id, department, roll_number, marks, suggestions)


def extract_pdf_text(file):
    """Return the readable text embedded in an uploaded PDF."""
    document = fitz.open(stream=file.read(), filetype="pdf")
    text_parts = []
    for page in document:
        page_text = page.get_text().strip()
        if page_text:
            text_parts.append(page_text)
    return "\n".join(text_parts)


def extract_ppt_text(file):
    """Return text from the shapes in an uploaded PowerPoint."""
    presentation = Presentation(file)
    text_parts = []
    for slide in presentation.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                text_parts.append(shape.text.strip())
    return "\n".join(text_parts)


def _chat_completion(messages, api_key, api_base, on_retry=None, **options):
    """Call the configured chat model, retrying temporary capacity errors."""
    openai.api_key = api_key
    openai.api_base = api_base

    while True:
        try:
            return openai.ChatCompletion.create(
                model=MODEL_NAME,
                messages=messages,
                **options,
            )
        except ServiceUnavailableError:
            if on_retry:
                on_retry("Server busy. Retrying in 2 seconds...")
            time.sleep(2)
        except RateLimitError:
            if on_retry:
                on_retry("Rate limit reached. Retrying in 12 seconds...")
            time.sleep(12)
        except openai.error.OpenAIError as error:
            raise RuntimeError(
                "The model request failed. Check the API key, model access, and document size."
            ) from error


def summarize_content(content, api_key, api_base, on_retry=None):
    prompt = (
        "Explain the following content in a clear, structured, and coherent way."
        "Use sub-topics and headings where appropriate. Break complex ideas into"
        " simple parts, give analogies if needed, and maintain logical flow."
        "Avoid skipping steps in the explanation. Instructions (bold for emphasis):"
        "- Use sub-topics and headings. - Break complex ideas into simple parts."
        "- Provide analogies where helpful. - Maintain logical flow, no skipping"
        " steps. - Output should be beginner-friendly but still thorough."
        " Here is the content:"
    )
    chunks = [content[index:index + 20000] for index in range(0, len(content), 20000)]
    summaries = []
    for chunk in chunks:
        response = _chat_completion(
            [{"role": "user", "content": prompt + chunk}],
            api_key,
            api_base,
            on_retry,
        )
        summaries.append(response["choices"][0]["message"]["content"])

    if len(summaries) == 1:
        return summaries[0]

    response = _chat_completion(
        [{"role": "user", "content": "Combine these section summaries into one clear, structured summary:\n\n" + "\n\n".join(summaries)}],
        api_key,
        api_base,
        on_retry,
    )
    return response["choices"][0]["message"]["content"]


def chat_about_content(
    messages, api_key, api_base, temperature, max_tokens, on_retry=None
):
    response = _chat_completion(
        messages,
        api_key,
        api_base,
        on_retry,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response["choices"][0]["message"]["content"]


def evaluate_paper(paper, department, api_key, api_base, answer=None):
    if answer is None:
        prompt = f"""MAIN NOTE -> THE TEXT IS PARASED FROM IMAGE SO IT WILL BE DISTORTED USE YOUR WHOLE TALENT TO UNDERSTAND IT
                            You are an evaluation assistant for student papers and experienced about 20 years in {department}.
                            Assgin marks correctly dont give randomly take a serious note on it
                            if the subject is maths and if person solved wrong then give how to solve it correctly also see every single and single and single step clearly all numbers 
                            When given the student's answers,your job is to evaluate and return the result in the exact format below:
                            Format Rules (must follow exactly):
                            1. First line: Write the total marks scored by the student out of 100 if not mentioned , else what is mentioned in the evaluvation script is considered . in the format:
                            Marks: <score>/Total Marks . IMPORTANT FOLLOW THIS
                            2. Second and third lines: Leave completely empty.
                            3. From the fourth line onward: For each question, provide a short, constructive suggestion describing where the student should improve and any mistakes they made. Mention the question number first.
                            - Example: Q1: You missed mentioning the key formula; revise the derivation steps.
                            - Keep feedback clear and specific to that question.
                            4. Do not include any explanations about your reasoning, only return the evaluation in the required format.
                            5. Use concise and professional language.
                            6. If the student did not answer a question, still include a suggestion for that question (e.g., "Q5: No answer provided, revise topic XYZ").Always follow this structure exactly."""
        user_content = f"Student Script:\n\n{paper}\n"
    else:
        prompt = f"""MAIN NOTE -> THE TEXT IS PARASED FROM IMAGE SO IT WILL BE DISTORTED USE YOUR WHOLE TALENT TO UNDERSTAND IT
                            You are an evaluation assistant for student papers and experienced about 20 years in {department}.
                            if the subject is maths and if person solved wrong then give how to solve it correctly also
                            Assgin marks correctly dont give randomly take a serious note on it
                            When given the student's answers and the correct answer sheet, your job is to evaluate and return the result in the exact format below:
                            Format Rules (must follow exactly):
                            1. First line: Write the total marks scored by the student out of 100 if not mentioned , else what is mentioned in the evaluvation script is considered . in the format:
                            Marks: <score>/Total Marks
                            2. Second and third lines: Leave completely empty.
                            3. From the fourth line onward: For each question, provide a short, constructive suggestion describing where the student should improve and any mistakes they made. Mention the question number first.
                            - Example: Q1: You missed mentioning the key formula; revise the derivation steps.
                            - Keep feedback clear and specific to that question.
                            4. Do not include any explanations about your reasoning, only return the evaluation in the required format.
                            5. Use concise and professional language.
                            6. If the student did not answer a question, still include a suggestion for that question (e.g., "Q5: No answer provided, revise topic XYZ").Always follow this structure exactly."""
        user_content = f"Student Script:\n{paper}\n\nAnswer Sheet:\n{answer}"

    response = _chat_completion(
        [
            {"role": "system", "content": prompt},
            {"role": "user", "content": user_content},
        ],
        api_key,
        api_base,
    )
    return response["choices"][0]["message"]["content"]


def youtube_search_prompt(suggestions, api_key, api_base, on_retry=None):
    instructions = """
suggest a youtube search for each in incorrect question 
which should me more realtistic and not fictional ,
most importantly just give the search prompts only not anything else strictly
"""
    messages = [
        {
            "role": "system",
            "content": instructions
            + "\n\n--- PDF Content Start ---\n"
            + suggestions
            + "\n--- PDF Content End ---",
        },
        {
            "role": "user",
            "content": "GIVE ME SEARCH PROMPTS FOR THE RESPECTIVE INCORRECT ANSWERS . ONLY GIVE PROPMTS AND ONE SEARCH PROMPT IN ONE LINE",
        },
    ]
    response = _chat_completion(messages, api_key, api_base, on_retry)
    return response["choices"][0]["message"]["content"]


def search_youtube(query, api_key, service_name, api_version, max_results=5):
    youtube = build(service_name, api_version, developerKey=api_key)
    response = youtube.search().list(
        q=query,
        part="id,snippet",
        maxResults=max_results,
    ).execute()

    results = []
    for item in response["items"]:
        if item["id"]["kind"] == "youtube#video":
            video_id = item["id"]["videoId"]
            url = f"https://www.youtube.com/watch?v={video_id}"
            results.append((item["snippet"]["title"], url))
    return results
