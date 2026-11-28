
import ollama


class LLMClient:

    def __init__(self, model="llama3.2:3b"):
        # Set the local language model
        self.model = model

    def generate(self, prompt):
        # Send the prompt to the local LLM
        response = ollama.chat(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            options={
                "temperature": 0.2,
                "num_predict": 256
            }
        )

        # Return the generated answer
        return response.message.content


# Test the LLM client
if __name__ == "__main__":

    client = LLMClient()

    question = (
        "In the context of GIS, what is the difference "
        "between raster and vector data? "
        "Explain in three sentences."
    )

    print("Question:", question)
    print("\nGenerating answer...")

    answer = client.generate(question)

    print("\nLLM response:")
    print(answer)
