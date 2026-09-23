# Summarisation Approach Investigation

## Project

AI-Assisted Academic Reading Tool

## Purpose

The project requires an AI-assisted summarisation component
to help undergraduate students understand academic papers.

Two possible approaches were considered:

1. OpenAI API
2. Hugging Face

## OpenAI API

OpenAI provides an API that can be integrated into the Flask
backend.

Advantages considered:

- Straightforward API integration
- High-quality general-purpose language models
- Suitable for generating structured academic summaries
- Less local computing infrastructure is required

Limitations considered:

- API usage can involve costs
- Internet access is required
- API availability depends on account access and available credits
- The API key must be securely stored

## Hugging Face

Hugging Face provides access to a large ecosystem of
machine-learning and natural-language-processing models.

Advantages considered:

- Large selection of summarisation models
- Some models can be used locally
- Potentially useful for experimenting with open models
- Can reduce dependence on a single commercial API

Limitations considered:

- Local models may require more computer resources
- Model selection and configuration can be more complicated
- Output quality can vary between models
- Running larger models locally may be slower

## Initial Development Test

An OpenAI integration was implemented in the Flask backend.

The API request was successfully sent during testing, but the
test account returned an insufficient-quota response because
there were no available API credits.

A local development summariser was therefore created so that
the application's summarisation workflow could continue to be
tested without depending on external API credits.

## Current Decision

The project will continue investigating the two approaches
before finalising the production summarisation method.

The final choice will consider:

- Summary quality
- Cost
- Response time
- Available computing resources
- Ease of integration
- Security
- Suitability for academic reading

## Next Steps

The selected summarisation approach will be integrated into
the main backend and tested using academic PDF content.
