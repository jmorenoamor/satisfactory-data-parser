import re
import json

from typing import List, Any
from pydantic import BaseModel, Field, model_serializer

class SatisfactoryKlass(BaseModel):

    name:str = Field(..., alias="ClassName")

class SatisfactoryMachine(BaseModel):

    name:str = Field()

class SatisfactoryItem(BaseModel):

    name:str = Field(..., alias="mDisplayName")
    class_name:str = Field(..., alias="ClassName")
    # sink_points:int = Field(..., alias="mResourceSinkPoints")

    # @model_serializer('json')
    # def custom_serializer(self) -> dict[str, Any]:
    #     return {
    #         "name": self.name,
    #         # Don't include secret in JSON
    #     }


class SatisfactoryRecipe(BaseModel):

    name:str = Field(..., alias="mDisplayName")
    class_name:str = Field(..., alias="ClassName")

class SatisfactorySchematic(BaseModel):

    name:str = Field(..., alias="mDisplayName")
    class_name:str = Field(..., alias="ClassName")
    full_name:str = Field(..., alias="FullName")
    type:str = Field(..., alias="mType")    
    tech_tier:int = Field(..., alias="mTechTier")


def main() -> None:

    INGREDIENTS_RE = r'\(ItemClass=\"(?P<ingredient>.+?)\",Amount=(?P<amount>\d+?)\),?'
    # INGREDIENTS_RE = r'\(ItemClass=\".+\'(?P<ingredient>.+?).+\'\",Amount=(?P<amount>\d+?)\),?'
    PRODUCED_IN_RE = r'"([^"]*)"'
    OBJECT_LIST_RE = r'"([^"]*)"'

    with open('data/data.json', mode='r', encoding="utf-8") as fd:
        raw:list = json.load(fd)


    # Items
    items:List[SatisfactoryItem] = []
    items_dict:dict[str,SatisfactoryItem] = {}
    for native_klass in raw:
        if native_klass['NativeClass'] == "/Script/CoreUObject.Class'/Script/FactoryGame.FGItemDescriptor'":
            for klass in native_klass["Classes"]:
                item:SatisfactoryItem = SatisfactoryItem(**klass)
                items.append(item)
                items_dict[item.class_name] = item
        if native_klass['NativeClass'] == "/Script/CoreUObject.Class'/Script/FactoryGame.FGResourceDescriptor'":
            for klass in native_klass["Classes"]:
                item:SatisfactoryItem = SatisfactoryItem(**klass)
                items.append(item)
                items_dict[item.class_name] = item

    with open('data/items.json', mode="w", encoding="utf-8") as fd:
        json.dump([item.model_dump() for item in items], fd, indent=2)

    with open('data/items_dict.json', mode="w", encoding="utf-8") as fd:
        _items_dict:dict = {}
        for item in items:
            _items_dict[item.class_name] = item.dict()
        json.dump(_items_dict, fd, indent=2)


    # Schematics
    schematics:list[SatisfactorySchematic] = []
    for native_klass in raw:
        if native_klass['NativeClass'] == "/Script/CoreUObject.Class'/Script/FactoryGame.FGSchematic'":
            for klass in native_klass["Classes"]:

                schematic:SatisfactorySchematic = SatisfactorySchematic(**klass)
                schematics.append(schematic)

                # print(schematic.model_dump())

                # print("")
                # print(klass['mType'], klass['mTechTier'], klass['mDisplayName'])

                # unlocked_recipes:list = []
                # unlocked_resources:list = []
                # unlocked_schematics:list = []

                # for unlock_group in klass['mUnlocks']:
                #     if unlock_group['Class'] == "BP_UnlockScannableResource_C":
                #         pass
                #     elif unlock_group['Class'] == "BP_UnlockRecipe_C":
                #         recipes:list = re.findall(OBJECT_LIST_RE, unlock_group['mRecipes'])
                #         for recipe in recipes:
                #             print("-", recipe)

    with open('data/schematics.json', mode="w", encoding="utf-8") as fd:
        json.dump([schematic.model_dump() for schematic in schematics], fd, indent=2)


    # Recipes
    recipes:List[SatisfactoryRecipe] = []
    for native_klass in raw:
        if native_klass['NativeClass'] != "/Script/CoreUObject.Class'/Script/FactoryGame.FGRecipe'":
            continue
        for klass in native_klass["Classes"]:
            # print("--", klass.get('ClassName'))
            recipe:SatisfactoryRecipe = SatisfactoryRecipe(**klass)
            recipes.append(recipe)
            print(recipe.model_dump())

            # Ingredients
            raw_ingredients:str = klass['mIngredients']
            matches = re.finditer(INGREDIENTS_RE, raw_ingredients)
            for match in matches:
                ingredient:dict = {
                    "item": match.group('ingredient').split("'")[1].split('.')[1],
                    "amount": match.group('amount')
                }
                print(items_dict[ingredient['item']])
                # print("I", match.group('ingredient').split("'")[1].split('.')[1], match.group('amount'))

    with open('data/recipes.json', mode="w", encoding="utf-8") as fd:
        json.dump([recipe.model_dump() for recipe in recipes], fd, indent=2)

    return


    for native_klass in raw:
        # print(native_klass['NativeClass'])

        # Recipes
        if native_klass['NativeClass'] == "/Script/CoreUObject.Class'/Script/FactoryGame.FGRecipe'":
            pass
            for klass in native_klass["Classes"]:

                # Produced in
                produced_in:list = re.findall(PRODUCED_IN_RE, klass['mProducedIn'])

                if '/Game/FactoryGame/Equipment/BuildGun/BP_BuildGun.BP_BuildGun_C' in produced_in:
                    continue
                if '/Script/FactoryGame.FGBuildGun' in produced_in:
                    continue
                if '/Game/FactoryGame/Buildable/Factory/AutomatedWorkBench/Build_AutomatedWorkBench.Build_AutomatedWorkBench_C' in produced_in:
                    produced_in.remove('/Game/FactoryGame/Buildable/Factory/AutomatedWorkBench/Build_AutomatedWorkBench.Build_AutomatedWorkBench_C')
                if '/Game/FactoryGame/Buildable/-Shared/WorkBench/BP_WorkshopComponent.BP_WorkshopComponent_C' in produced_in:
                    produced_in.remove('/Game/FactoryGame/Buildable/-Shared/WorkBench/BP_WorkshopComponent.BP_WorkshopComponent_C')
                if '/Game/FactoryGame/Buildable/-Shared/WorkBench/BP_WorkBenchComponent.BP_WorkBenchComponent_C' in produced_in:
                    produced_in.remove('/Game/FactoryGame/Buildable/-Shared/WorkBench/BP_WorkBenchComponent.BP_WorkBenchComponent_C')
                if '/Script/FactoryGame.FGBuildableAutomatedWorkBench' in produced_in:
                    produced_in.remove('/Script/FactoryGame.FGBuildableAutomatedWorkBench')

                if not produced_in:
                    continue

                print("")
                print(klass['mDisplayName'], "in", produced_in)

                # Ingredients
                raw_ingredients:str = klass['mIngredients']
                matches = re.finditer(INGREDIENTS_RE, raw_ingredients)
                for matchNum, match in enumerate(matches, start=1):
                    print("I", match.group('ingredient'), match.group('amount'))

                # Products
                raw_products:str = klass['mProduct']
                matches = re.finditer(INGREDIENTS_RE, raw_products)
                for matchNum, match in enumerate(matches, start=1):
                    print("P", match.group('ingredient'), match.group('amount'))


        # Machines
        if native_klass['NativeClass'] == "/Script/CoreUObject.Class'/Script/FactoryGame.FGBuildableResourceExtractor'":
            pass
        if native_klass['NativeClass'] == "/Script/CoreUObject.Class'/Script/FactoryGame.FGBuildableManufacturerVariablePower'":
            pass
        if native_klass['NativeClass'] == "/Script/CoreUObject.Class'/Script/FactoryGame.FGBuildableManufacturer'":
            pass
