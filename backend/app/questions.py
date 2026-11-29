import random

class Questions:
    @staticmethod
    def get_question(question_type):
        if question_type == "stoichiometry":
            return Questions.stoichiometry()
        elif question_type == "balancing":
            return Questions.balancing()
        elif question_type == "molarity":
            return Questions.molarity()
        else:
            return {"error": "Invalid question type"}

    @staticmethod
    def stoichiometry():
        reactions = [
            {"reactants": {"H2": 2, "O2": 1}, "products": {"H2O": 2}},
            {"reactants": {"N2": 1, "H2": 3}, "products": {"NH3": 2}},
        ]

        reaction = random.choice(reactions)
        reactant_moles = {reactant: random.randint(1, 10) for reactant in reaction["reactants"]}

        limiting_reagent = min(
            reaction["reactants"],
            key=lambda r: reactant_moles[r] / reaction["reactants"][r],
        )
        limiting_moles = reactant_moles[limiting_reagent] / reaction["reactants"][limiting_reagent]
        product_moles = {
            product: round(ratio * limiting_moles, 2)
            for product, ratio in reaction["products"].items()
        }

        question = (
            f"Given {', '.join(f'{m} moles of {r}' for r, m in reactant_moles.items())}, "
            f"what is the balanced equation with hashtags and how many moles of each product are formed? "
            f"The reaction is: {Questions.format_reaction(reaction, use_hashtags=True)}"
        )
        answer = {
            "balanced_equation": Questions.format_reaction(reaction, use_hashtags=True),
            "products": product_moles,
        }
        return {"question": question, "answer": answer}

    @staticmethod
    def format_reaction(reaction, use_hashtags=False):
        reactants = " + ".join(
            [f"{'#' if use_hashtags else ''}{coef}{compound}" for compound, coef in reaction["reactants"].items()]
        )
        products = " + ".join(
            [f"{'#' if use_hashtags else ''}{coef}{compound}" for compound, coef in reaction["products"].items()]
        )
        return f"{reactants} -> {products}"

    @staticmethod
    def balancing():
        equations = [
            {"equation": "H2 + O2 -> H2O", "answer": "2H2 + O2 -> 2H2O"},
            {"equation": "N2 + H2 -> NH3", "answer": "N2 + 3H2 -> 2NH3"},
        ]
        selected = random.choice(equations)
        return {"question": f"Balance the equation: {selected['equation']}", "answer": selected["answer"]}

    @staticmethod
    def molarity():
        moles = random.randint(1, 5)
        volume = random.randint(1, 3)
        molarity = round(moles / volume, 2)
        return {
            "question": f"What is the molarity of a solution with {moles} moles of solute in {volume} liters of solution?",
            "answer": str(molarity),
        }