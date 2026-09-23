# Week 1 Development Log

## Project

AI-Assisted Academic Reading Tool

## Week

Week 1

## Completed Development

- Created the project repository.
- Set up the Flask backend.
- Created a Python virtual environment.
- Installed the required backend packages.
- Created the React frontend using Vite.
- Created the initial academic reading interface.
- Implemented PDF file upload.
- Implemented PDF text extraction using PyMuPDF.
- Created the SQLite database.
- Created the papers database table.
- Created the summaries database table.
- Created the quiz_results database table.
- Connected PDF extraction with database storage.
- Implemented an OpenAI summarisation service.
- Tested the OpenAI API connection.
- Created a local development summariser for continued workflow testing.

## Problem Encountered

The OpenAI API test returned an insufficient-quota response
because the API account had no available credits.

## Response to the Problem

The OpenAI integration was kept in the project, while a local
development summariser was created to allow continued testing
without depending on external API credits.

## Research

Investigated OpenAI API and Hugging Face as possible
summarisation approaches, considering cost, accuracy,
resources, integration complexity and suitability.

## Next Week

- Finalise the summarisation approach.
- Integrate the selected approach into the backend.
- Build the guided-reading workflow.
- Add prompts for methodology, discussion and limitations.
- Build the retention quiz.
- Continue recording development progress.
- Align GitHub commits with development work.
