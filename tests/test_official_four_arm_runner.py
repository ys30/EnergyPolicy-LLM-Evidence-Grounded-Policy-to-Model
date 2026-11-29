"""No live API calls. Verify explicit opt-in before client import or any network."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.run_openai_four_arms import run

class OfficialFourArmSafetyTests(unittest.TestCase):
    def test_cannot_run_paid_provider_without_explicit_switch(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"prepared.json"
            f.write_text(json.dumps({"kind":
                "REAL_EMBEDDING_OFFICIAL_PROMPT_PREPARATION_NO_LLM_CALLS",
                "records":[{"status":"PREPARED_NOT_EXECUTED"}]}))
            output=Path(tmp)/"responses.json"
            with patch.dict(os.environ,{"OPENAI_API_KEY":"TEST_DUMMY_ONLY"}):
                with self.assertRaisesRegex(ValueError,"explicit"):
                    run(f,output,"synthetic-model-id",False)
            self.assertFalse(output.exists())

    def test_reject_missing_secret_before_model_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"prepared.json"
            f.write_text(json.dumps({"kind":
                "REAL_EMBEDDING_OFFICIAL_PROMPT_PREPARATION_NO_LLM_CALLS",
                "records":[{"status":"PREPARED_NOT_EXECUTED"}]}))
            with patch.dict(os.environ,{},clear=True):
                with self.assertRaisesRegex(ValueError,"OPENAI_API_KEY"):
                    run(f,Path(tmp)/"responses.json","synthetic-model",True)

    def test_bad_manifest_cannot_start_provider(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"prepared.json"
            f.write_text(json.dumps({"kind":"UNRELATED","records":[]}))
            with self.assertRaisesRegex(ValueError,"Incorrect source manifest"):
                run(f,Path(tmp)/"responses.json","synthetic-model",False)
if __name__=="__main__":
    unittest.main()
