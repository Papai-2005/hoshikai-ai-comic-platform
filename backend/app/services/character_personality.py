from app.ai.schemas.character import (
    CharacterObservation,
    CharacterPersonalityAnalysis,
    CharacterPersonalityEvidence,
)


# Initial transparent rules. These are illustrative indicators,
# not definitive psychological conclusions.
PERSONALITY_RULES = {
    "brave": {
        "actions": ["protecting", "rescuing", "fighting"],
        "dialogue": ["i am not afraid", "i will protect"],
    },
    "kind": {
        "actions": ["helping", "comforting", "sharing"],
        "dialogue": ["are you okay", "let me help"],
    },
    "determined": {
        "actions": ["training", "persevering", "continuing"],
        "dialogue": ["i won't give up", "never give up"],
    },
}


def analyze_character_personality(
    observations: list[CharacterObservation],
) -> list[CharacterPersonalityAnalysis]:
    """Extract evidence-backed personality indicators."""

    grouped: dict[str, CharacterPersonalityAnalysis] = {}

    for observation in observations:
        label = observation.character_label.strip()

        if not label:
            continue

        key = label.casefold()

        if key not in grouped:
            grouped[key] = CharacterPersonalityAnalysis(
                character_label=label,
            )

        analysis = grouped[key]

        for indicator, rules in PERSONALITY_RULES.items():

            for action in observation.actions:
                normalized_action = action.casefold().strip()

                if normalized_action in rules["actions"]:
                    analysis.evidence.append(
                        CharacterPersonalityEvidence(
                            indicator=indicator,
                            evidence_type="action",
                            evidence_text=action,
                            page_number=observation.page_number,
                        )
                    )

            for dialogue in observation.dialogue:
                normalized_dialogue = dialogue.casefold().strip()

                if any(
                    phrase in normalized_dialogue
                    for phrase in rules["dialogue"]
                ):
                    analysis.evidence.append(
                        CharacterPersonalityEvidence(
                            indicator=indicator,
                            evidence_type="dialogue",
                            evidence_text=dialogue,
                            page_number=observation.page_number,
                        )
                    )

    results = []

    for analysis in grouped.values():
        analysis.indicators = sorted({
            evidence.indicator
            for evidence in analysis.evidence
        })
        results.append(analysis)

    return results
