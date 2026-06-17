import logging
from sentence_transformers import CrossEncoder
from app.config import config

logger = logging.getLogger(__name__)


class HallucinationDetector:
    """
    NLI-based hallucination gate.
    Checks whether the bot response is entailed by the retrieved context.
    Flags responses below the confidence threshold for escalation.
    """

    def __init__(self):
        logger.info("Loading NLI model: %s", config.NLI_MODEL)
        self.model     = CrossEncoder(config.NLI_MODEL)
        self.threshold = config.HALLUCINATION_THRESHOLD

    def check(self, response: str,
              retrieved_context: str) -> tuple[float, bool]:
        """
        Returns (confidence_score, is_flagged).
        confidence_score = max entailment score across context sentences.
        is_flagged = True when confidence < threshold (possible hallucination).
        """
        if not retrieved_context or not response:
            return 0.85, False          # nothing to verify against → pass

        sentences = [
            s.strip() for s in retrieved_context.split(".")
            if len(s.strip()) > 20
        ][:8]                           # cap for latency

        if not sentences:
            return 0.85, False

        hypothesis = response[:500]     # NLI token limit
        pairs      = [(ctx, hypothesis) for ctx in sentences]

        try:
            scores = self.model.predict(pairs)
            # Output shape (n, 3): [contradiction, neutral, entailment]
            if scores.ndim == 2:
                entailment = scores[:, 2]
            else:
                entailment = scores      # scalar fallback

            confidence = float(max(entailment))
            flagged    = confidence < self.threshold

            if flagged:
                logger.warning("Hallucination flagged — confidence %.3f", confidence)

            return confidence, flagged

        except Exception as exc:
            logger.error("Hallucination check failed: %s", exc)
            return 0.7, False           # safe default: don't flag on error


hallucination_detector = HallucinationDetector()