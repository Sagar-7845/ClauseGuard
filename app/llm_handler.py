import json
import requests
import re
import logging
from typing import Dict, Any, Optional
import os
from dotenv import load_dotenv

load_dotenv()

# Configure logging to track LLM interactions
logger = logging.getLogger("llm_handler")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)


class OpenRouterLLMHandler:
    def __init__(self, model_name="x-ai/grok-4.1-fast:free"):
        self.model_name = model_name
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        self.api_key = os.environ.get("OPENROUTER_API_KEY")

    def generate_response(
        self, prompt: str, max_tokens: int = 1000, temperature: float = 0.1
    ) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model_name,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        """
                        You are a precise JSON-only API. 
                        You must NOT output any conversational text, markdown blocks, or explanations. 
                        Output ONLY a valid JSON object matching the requested structure.
                        """
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
        }

        response = requests.post(self.base_url, headers=headers, json=payload)
        # response = {
        #     "id": "gen-1763976200-ZrAZfKcD62QI7CZKx1kp",
        #     "provider": "xAI",
        #     "model": "x-ai/grok-4.1-fast:free",
        #     "object": "chat.completion",
        #     "created": 1763976200,
        #     "choices": [
        #         {
        #             "logprobs": None,
        #             "finish_reason": "stop",
        #             "native_finish_reason": "completed",
        #             "index": 0,
        #             "message": {
        #                 "role": "assistant",
        #                 "content": '{\n  "category_scores": {\n    "Data Collection": {\n      "score": 80,\n      "severity": "MEDIUM",\n      "reasoning": "The policy details categories of personal data collected, such as \'Identifiers and similar information such as your name and password, phone number, and address, as well as unique identifiers tied to the browser, application, or device youre using\' and \'Demographic informatio\', IP addresses, location from devices, and activity data like \'recent activity in Gmail, such as the IP addresses that accessed your mail, the associated location\'. It aligns with Article 30 by describing processing activities but lacks full specificity on all sources and purposes, making it generally compliant with minor vagueness."\n    },\n    "Third-Party Sharing": {\n      "score": 85,\n      "severity": "MEDIUM",\n      "reasoning": "Disclosures include sharing with \'partners like publishers, advertisers, developers, or rights holders\', \'domain administrator and resellers who manage your account\' who can \'Access and retain information stored in your account, like your email\', third-party apps with \'explicit consent to share any sensitive personal information\', and advertisers for \'personalized ads based on information from the advertiser\'. It mentions \'Learn more about these partners and how they use your information\', providing good transparency on recipients and purposes under Article 29, though some links imply further details not in extracts."\n    },\n    "Data Retention": {\n      "score": 20,\n      "severity": "CRITICAL",\n      "reasoning": "No specific retention periods or criteria are mentioned in the extracts, such as how long identifiers, activity data, or location information is kept. Phrases like \'Your Chrome browsing history is only saved to your account if youve enabled Chrome synchronization\' imply user control but fail to address GDPR Art 5(1)(e) storage limitation, making it non-compliant with key disclosures."\n    },\n    "User Rights": {\n      "score": 70,\n      "severity": "HIGH",\n      "reasoning": "Users can \'edit or delete your account at any time through your Google Account settings\', with \'controls to review and manage third party apps and sites you have given access to data\', \'Privacy Checkup\', and ability to \'update, manage, export, and delete your information\'. Policy changes note \'We will not reduce your rights under this Privacy Policy without your explicit consent\', but lacks explicit GDPR rights like access, rectification, or objection, relying on general controls."\n    },\n    "Consent Mechanisms": {\n      "score": 85,\n      "severity": "MEDIUM",\n      "reasoning": "Explicit consent is required for \'share any sensitive personal information\', features like \'turn your Android devices location on or off\', \'Timeline if you want to create a private map\', and \'Web App Activity setting is enabled\'. It avoids sensitive categories \'like race, religion, sexual orientation, or health\' without using them for ads, aligning well with GDPR consent requirements (Art 4,7), though granularity could be higher."\n    },\n    "Security Measures": {\n      "score": 95,\n      "severity": "LOW",\n      "reasoning": "Strong measures detailed: \'We use encryption to keep your data private while in transit\', \'Safe Browsing, Security Checkup, and 2 Step Verification\', \'review our information collection, storage, and processing practices, including physical security measures, to prevent unauthorized access\', and \'restrict access to personal information to Google employees, contractors, and agents who need that informa\'. This is specific, user-friendly, and clearly GDPR compliant under Art 32."\n    },\n    "Children\'s Privacy": {\n      "score": 30,\n      "severity": "CRITICAL",\n      "reasoning": "Mentions services like \'YouTube Kids\', \'Google Workspace for Education\', and age verification \'to verify that you meet age requirements, if, for example, you enter an incorrect birthday\', but no specific protections for children\'s data processing, parental consent, or Art 8 compliance, rendering it risky and non-compliant."\n    },\n    "Cross-Border Transfers": {\n      "score": 10,\n      "severity": "CRITICAL",\n      "reasoning": "No mentions of international transfers, adequacy decisions, SCCs, or safeguards despite global services and US references (e.g., \'Some U.S. state privacy laws\'). Lacks critical GDPR Chapter V disclosures, highly non-compliant."\n    }\n  },\n  "overall_score": 59,\n  "summary": "Generally good on collection, sharing, consent, and security, but critically deficient in retention, children\'s privacy, and cross-border transfers, leading to average compliance."\n}',
        #                 "refusal": None,
        #                 "reasoning": None,
        #                 "reasoning_details": [
        #                     {
        #                         "id": "rs_f5f0f239-a6e8-40b6-842e-8e92902c5a9e",
        #                         "format": "xai-responses-v1",
        #                         "index": 0,
        #                         "type": "reasoning.encrypted",
        #                         "data": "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",
        #                     }
        #                 ],
        #             },
        #         }
        #     ],
        #     "usage": {
        #         "prompt_tokens": 2967,
        #         "completion_tokens": 1932,
        #         "total_tokens": 4899,
        #         "completion_tokens_details": {"reasoning_tokens": 973},
        #     },
        # }
        rjson = response.json()
        result = {"success": "true"}

        if rjson["choices"][0]["message"]["content"] != "":
            result["data"] = json.loads(rjson["choices"][0]["message"]["content"])
        elif rjson["choices"][0]["message"]["reasoning"]:
            result["data"] = json.load(rjson["choices"][0]["message"]["reasoning"])
        else:
            return '{"message":"Invalid response from LLM"}'
        return result


class LLMHandler:
    """
    Robust LLM Handler for Ollama (Llama 3.2).
    Replaces the old MockLLM logic with direct, enforced JSON generation.
    """

    def __init__(
        self,
        llm_type: str = "ollama",
        model_name: str = "llama3.2:1b",
        base_url: str = "http://localhost:11434",
    ):
        self.llm_type = llm_type
        self.model_name = model_name
        self.api_url = f"{base_url}/api/generate"
        self.headers = {"Content-Type": "application/json"}

        # Verify connection on startup
        try:
            requests.get(base_url, timeout=2)
            print(f"   🤖 LLM Handler initialized: {model_name} at {base_url}")
        except requests.exceptions.ConnectionError:
            print(
                f"   ⚠️ WARNING: Could not connect to Ollama at {base_url}. Is it running?"
            )

    def generate_response(
        self, prompt: str, max_tokens: int = 2000, temperature: float = 0.1
    ) -> Dict[str, Any]:
        """
        Sends a prompt to the LLM and guarantees a structured JSON response.
        """
        # 1. Construct a strict System Prompt to override conversational behavior
        system_instruction = (
            "You are a precise JSON-only API. "
            "You must NOT output any conversational text, markdown blocks, or explanations. "
            "Output ONLY a valid JSON object matching the requested structure."
        )

        # Combine instructions
        final_prompt = (
            f"{system_instruction}\n\nUSER REQUEST:\n{prompt}\n\nJSON RESPONSE:"
        )

        # 2. Prepare payload with "json" format enforcement
        payload = {
            "model": self.model_name,
            "prompt": final_prompt,
            "stream": False,
            "format": "json",  # This forces Ollama to output valid JSON
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
                "top_p": 0.9,
                "stop": [
                    "```",
                    "User:",
                    "System:",
                    "Note:",
                ],  # Stop tokens to prevent hallucinations
            },
        }

        try:
            # 3. Execute Request
            response = requests.post(
                self.api_url, json=payload, headers=self.headers, timeout=120
            )
            print(response.json()["response"])
            response.raise_for_status()

            raw_response = response.json()
            raw_text = raw_response.get("response", "")

            # 4. Parse and Validate
            json_data = self._extract_json(raw_text)

            if json_data is not None:
                return {"success": True, "data": json_data}
            else:
                logger.error(f"Failed to parse JSON. Raw output: {raw_text[:200]}...")
                return {
                    "success": False,
                    "error": "Model generated invalid JSON",
                    "raw": raw_text,
                }

        except requests.exceptions.ConnectionError:
            return {
                "success": False,
                "error": "Connection refused. Ensure Ollama is running.",
            }
        except Exception as e:
            logger.error(f"LLM Error: {str(e)}")
            return {"success": False, "error": str(e)}

    def _extract_json(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Clean and extract JSON from the raw response text.
        Even with format="json", models sometimes add whitespace or nesting.
        """
        if not text:
            return None

        # Attempt 1: Direct Parsing
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Attempt 2: Strip Markdown code blocks (common in Llama 3)
        clean_text = re.sub(r"^```json\s*", "", text, flags=re.MULTILINE)
        clean_text = re.sub(r"^```\s*", "", clean_text, flags=re.MULTILINE)
        clean_text = re.sub(r"```$", "", clean_text, flags=re.MULTILINE)

        try:
            return json.loads(clean_text)
        except json.JSONDecodeError:
            pass

        # Attempt 3: Aggressive Regex Extraction (Find the outermost {})
        try:
            match = re.search(r"(\{.*\})", text, re.DOTALL)
            if match:
                return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

        return None
