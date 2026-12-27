import random

from mendeleev import element


class Questions:
    @staticmethod
    def get_question(question_type):
        """
        Method to get a question based on the question type.
        """
        if question_type == "stoichiometry":
            return Questions.stoichiometry()
        elif question_type == "balancing":
            return Questions.balancing()
        elif question_type == "molarity":
            return Questions.molarity()
        elif question_type == "thermal_equilibrium":
            return Questions.thermal_equilibrium()
        else:
            return {"error": "Invalid question type"}

    @staticmethod
    def stoichiometry():
        """
        Generates a stoichiometry question with limiting reagent calculations.
        Example: "Given 3 moles of H2 and 2 moles of O2, how many moles of H2O are produced?"
        """
        # Define reactions with their mole ratios
        reactions = [
            {"reactants": {"H2": 2, "O2": 1}, "products": {"H2O": 2}},  # 2H2 + O2 -> 2H2O
            {"reactants": {"N2": 1, "H2": 3}, "products": {"NH3": 2}},  # N2 + 3H2 -> 2NH3
            {
                "reactants": {"C3H8": 1, "O2": 5},
                "products": {"CO2": 3, "H2O": 4},
            },  # C3H8 + 5O2 -> 3CO2 + 4H2O
            {
                "reactants": {"CH4": 1, "O2": 2},
                "products": {"CO2": 1, "H2O": 2},
            },  # CH4 + 2O2 -> CO2 + 2H2O
        ]

        # Randomly select a reaction
        reaction = random.choice(reactions)

        # Randomly assign moles for each reactant
        reactant_moles = {reactant: random.randint(1, 10) for reactant in reaction["reactants"]}

        # Calculate the limiting reagent
        limiting_reagent = None
        limiting_moles = float("inf")
        for reactant, ratio in reaction["reactants"].items():
            # Calculate how many "reaction units" can be formed with the available moles
            available_moles = reactant_moles[reactant] / ratio
            if available_moles < limiting_moles:
                limiting_moles = available_moles
                limiting_reagent = reactant

        # Calculate the amount of each product formed based on the limiting reagent
        product_moles = {
            product: round(ratio * limiting_moles, 2)
            for product, ratio in reaction["products"].items()
        }

        # Generate the question
        reactants_str = " and ".join(
            [f"{moles} moles of {reactant}" for reactant, moles in reactant_moles.items()]
        )
        question = (
            f"Given {reactants_str}, what is the limiting reagent and how many moles of the first "
            "product are formed? "
            f"The reaction is: {Questions.format_reaction(reaction)}"
        )

        # Prepare the answer
        answer = {
            "limiting_reagent": limiting_reagent,
            "products": product_moles,
        }

        return {"question": question, "answer": answer, "type": "stoichiometry"}

    @staticmethod
    def format_reaction(reaction):
        """
        Formats a reaction dictionary into a readable string.
        Example: "2H2 + O2 -> 2H2O"
        """
        reactants = " + ".join(
            [f"{coef}{compound}" for compound, coef in reaction["reactants"].items()]
        )
        products = " + ".join(
            [f"{coef}{compound}" for compound, coef in reaction["products"].items()]
        )
        return f"{reactants} -> {products}"

    # Temp that is just a placeholder so we could have 3
    @staticmethod
    def balancing():
        """
        Generates a balancing chemical equation question.
        Example: "Balance the equation: H2 + O2 -> H2O"
        """
        equations = [
            {"equation": "H2 + O2 -> H2O", "answer": "2H2 + O2 -> 2H2O"},
            {"equation": "N2 + H2 -> NH3", "answer": "N2 + 3H2 -> 2NH3"},
            {"equation": "C3H8 + O2 -> CO2 + H2O", "answer": "C3H8 + 5O2 -> 3CO2 + 4H2O"},
            {"equation": "Na + Cl2 -> NaCl", "answer": "2Na + Cl2 -> 2NaCl"},
            {"equation": "Al + O2 -> Al2O3", "answer": "4Al + 3O2 -> 2Al2O3"},
            {"equation": "Fe + O2 -> Fe2O3", "answer": "4Fe + 3O2 -> 2Fe2O3"},
            {"equation": "KClO3 -> KCl + O2", "answer": "2KClO3 -> 2KCl + 3O2"},
            {"equation": "C2H6 + O2 -> CO2 + H2O", "answer": "2C2H6 + 7O2 -> 4CO2 + 6H2O"},
            {"equation": "Al + HCl -> AlCl3 + H2", "answer": "2Al + 6HCl -> 2AlCl3 + 3H2"},
            {
                "equation": "NaOH + H2SO4 -> Na2SO4 + H2O",
                "answer": "2NaOH + H2SO4 -> Na2SO4 + 2H2O",
            },
        ]
        selected = random.choice(equations)

        question = f"Balance the equation: {selected['equation']}"
        answer = selected["answer"]

        return {"question": question, "answer": answer, "type": "balancing"}

    # Temp that is just a placeholder so we could have 3
    @staticmethod
    def molarity():
        """
        Generates a molarity question.
        Example: "What is the molarity of a solution with 2 moles of solute in 1 liter of solution?"
        """
        solute = random.choice(["NaCl", "KNO3", "glucose"])
        moles = random.randint(1, 10)
        volume = random.randint(1, 5)  # Volume in liters
        molarity = round(moles / volume, 2)

        question = (
            f"What is the molarity of a solution with {moles} moles of {solute} "
            f"in {volume} liters of solution?"
        )
        answer = str(molarity)

        return {"question": question, "answer": answer, "type": "molarity"}

    @staticmethod
    def thermal_equilibrium():
        """Generate a metal-in-water thermal equilibrium question."""
        metal = element(random.choice(["Al", "Cu", "Fe", "Zn"]))
        metal_mass = random.randint(20, 100)
        metal_initial_temp = random.randint(0, 100)
        water_mass = random.randint(100, 300)
        water_initial_temp = random.randint(15, 30)
        water_specific_heat = 4.184

        # I think this mass works out but if you could double check Alden (or anyone who has done AP Chem)
        final_temp = (
            metal_mass * metal.specific_heat * metal_initial_temp
            + water_mass * water_specific_heat * water_initial_temp
        ) / (metal_mass * metal.specific_heat + water_mass * water_specific_heat)

        question = (
            "A "
            + str(metal_mass)
            + " g sample of "
            + metal.name
            + " at "
            + str(metal_initial_temp)
            + " °C (specific heat "
            + str(metal.specific_heat)
            + " J/(g·°C)) is placed in "
            + str(water_mass)
            + " g of water at "
            + str(water_initial_temp)
            + " °C. Assuming no heat is lost to the surroundings, what is the final "
            "temperature of both the metal and the water? Use 4.184 J/(g·°C) for "
            "water and round to the nearest whole degree Celsius."
        )
        return {
            "question": question,
            "answer": str(int(final_temp + 0.5)),
            "type": "thermal_equilibrium",
        }
