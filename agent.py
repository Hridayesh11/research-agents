import time

from google.genai import errors, types


class Agent:
    def __init__(self, name, system_instruction, client):
        self.name = name
        self.system_instruction = system_instruction
        self.client = client

    def run(self, prompt):
        try:
            return self._request_text(prompt)
        except (errors.ClientError, errors.ServerError) as error:
            if error.code == 429:
                delay = 60
            elif error.code == 503:
                delay = 10
            else:
                raise

            print(f"{self.name}: Gemini returned {error.code}. Retrying in {delay} seconds...")
            time.sleep(delay)
            return self._request_text(prompt)

    def _request_text(self, prompt):
        print(f"[{self.name}] Input: {prompt[:120]!r}")

        response = self.client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=self.system_instruction,
            ),
        )

        text = response.text
        print(f"[{self.name}] Output: {(text or '')[:120]!r}")
        return text