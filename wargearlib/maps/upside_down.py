

from wargearlib.general import WGMap

class TheUpsideDownMap(WGMap):
    """
    Represents "The Upside Down" map in the WarGear game.
    """

    def __init__(self):

        # Initialize the base class
        super().__init__()
        self.map_height = 1200
        self.map_width = 964
        self.territory_id_map = {}

        # 595 & 605 for vertical split


    def create_xml(self, input_xml_file = None):
        self.load_map_from_file(input_xml_file)
        self.debug = True


        # create upsidedown territories
        # for each existing territory, create an upside down version
        for territory in self.getAllTerritoryElements():

            # use the same name, but backwards
            name = territory.getAttribute("name")[::-1]

            # offset the coordinates to be below the original map
            # flipped in the y axis
            xpos = territory.getAttribute("xpos")
            ypos = str(self.map_height - int(territory.getAttribute("ypos")))
            unit_placement = "Disabled"
            scenario_units = "1" #territory.getAttribute("scenario_units")

            # scenario_type="Neutral" scenario_seat="0" scenario_units="2"
            upsidedown_territory_id = str(self.addTerritory(name=name, xpos=xpos, ypos=ypos, unit_placement=unit_placement,
                                                            scenario_units = scenario_units, scenario_type="Neutral", scenario_seat="0" )).strip()

            # create a map between new and old territory ids

            self.territory_id_map[territory.getAttribute("tid")] = upsidedown_territory_id
            if self.debug:
                print(f"Created upside-down territory ID {upsidedown_territory_id} for original territory ID {territory.getAttribute('tid')}")

        if self.debug:
            print("Territory ID map:")
            for original_id in self.territory_id_map.keys():
                #print(f"  Original ID {original_id} -> Upside-down ID {self.territory_id_map[original_id]}")
                # print repr and type of the keys and values
                print(f"    Original ID repr: {repr(original_id)}, type: {type(original_id)}")
                print(f"    Upside-down ID repr: {repr(self.territory_id_map[original_id])}, type: {type(self.territory_id_map[original_id])}")


        # add equivalent borders between new territories based on the old ones
        for territory in self.territory_id_map.keys():
            if self.debug:
                print(f"Adding borders for upside-down territory ID {self.territory_id_map[territory]} based on original territory ID {territory}")
            for neighbor in self.getNeighborIDsFromID(territory):
                neighbor = str(neighbor).strip()
                upsidedown_territory_id = self.territory_id_map[territory]
                # print type and repr for debugging
                if self.debug:
                    print(f"based on original territory ID {repr(territory)} (type: {type(territory)})")
                    print(f"  neighbor original territory ID {repr(neighbor)} (type: {type(neighbor)})")
                    print(f"Adding border from upside-down territory ID {repr(upsidedown_territory_id)} (type: {type(upsidedown_territory_id)}) to")
                    print(f"    upside-down neighbor territory ID {repr(self.territory_id_map[neighbor])} (type: {type(self.territory_id_map[neighbor])})")

                # TODO - i guess this might be adding each border twice?  Once from each direction...
                self.addBorder(upsidedown_territory_id, self.territory_id_map[neighbor], ftattackmod="1", tfattackmod="1")



        # add equivalent continents based on the old ones
        for continent in self.getAllContinentElements():
            name = continent.getAttribute("name")[::-1]
            continent_members = self.getContinentMembersFromName(continentName=continent.getAttribute("name"))
            # convert comma separated string to set of upside-down territory ids
            continent_members_set = set(continent_members.split(","))
            upsidedown_continent_territories_set = set()
            for member in continent_members_set:
                upsidedown_continent_territories_set.add(self.territory_id_map[str(member)])
            # convert to set to comma separated string
            upsidedown_continent_territories = ",".join(upsidedown_continent_territories_set)

            self.addContinent(continentName=name, memberIDs=upsidedown_continent_territories, bonus=continent.getAttribute("bonus"))


        # reset continent bonuses to be # territories /3 instead of # territories /2
        for continent in self.getAllContinentElements():
            continentName = continent.getAttribute("name")
            memberIDs = self.getContinentMembersFromName(continentName)
            num_territories = len(memberIDs.split(","))
            new_bonus = str((num_territories + 2) // 3) # integer division rounding up
            continent.setAttribute("bonus", new_bonus)
            if self.debug:
                print(f"Updated continent '{continentName}' bonus to {new_bonus} based on {num_territories} territories")

        # add hordes factory.  If you have all bordering territories you take the flipped territory with a factory
        continentNameSuffix = "_gate"
        for original_territory_id, upsidedown_territory_id in self.territory_id_map.items():

            # RSU gates
            territoryElement = self.getTerritoryElement(original_territory_id)
            territoryName = territoryElement.getAttribute("name")
            hordesTerritoryName = territoryName + continentNameSuffix

            # collect neighboring territory ids & self
            HordesTerritoryIds = self.getNeighborIDsFromID(original_territory_id)
            HordesTerritoryIds.add(original_territory_id)

            # this takes 3 factories so that you capture the territory, but not the units.
            # 1) a standard factory that gives you +100 - this only fires if it's already owned by you.
            # 2) a universal factory that subtracts 100 - if you owned the factory you are back to where you started, if you didn't own the factory it is now at 0 or 1 (depending on abandon).
            # 3) an autocapture factory of +2. Now you capture it. If you owned it at the beginning you are up 1 unit. If you didn't own it, you now own it with 2 unit.

            self.addContinentFromMemberIDSet("1-"+hordesTerritoryName, HordesTerritoryIds, factory=upsidedown_territory_id, factoryType="Standard", bonus="100")
            self.addContinentFromMemberIDSet("2-"+hordesTerritoryName, HordesTerritoryIds, factory=upsidedown_territory_id, factoryType="Universal", bonus="-100")
            self.addContinentFromMemberIDSet("3-"+hordesTerritoryName, HordesTerritoryIds, factory=upsidedown_territory_id, factoryType="AutoCapture", bonus="2")


            # USD Gates

            # territoryElement = self.getTerritoryElement(upsidedown_territory_id)
            # territoryName = territoryElement.getAttribute("name")
            # hordesTerritoryName = territoryName + continentNameSuffix
            #
            # # collect neighboring territory ids & self
            # HordesTerritoryIds = self.getNeighborIDsFromID(upsidedown_territory_id)
            # HordesTerritoryIds.add(upsidedown_territory_id)
            #
            # self.addContinentFromMemberIDSet(hordesTerritoryName, HordesTerritoryIds, factory=original_territory_id, factoryType="AutoCapture")

        # add a self factory for every territory in the upside down
        for upsidedown_territory_id in self.territory_id_map.values():
            self.addContinentFromMemberIDSet("self-" + upsidedown_territory_id, {upsidedown_territory_id},
                                             factory=upsidedown_territory_id, factoryType="Standard", bonus="1")
        # No longer doing this - add very weak borders between original and upside-down territories  (not fortify-only so that we can also pick up vision with medium fog)

        # add one way borders from upside-down territories to original territories
        # and vision borders from original territories to upside-down territories
        for original_territory_id, upsidedown_territory_id in self.territory_id_map.items():
            self.addBorder(upsidedown_territory_id, original_territory_id, direction="One-way", ftattackmod="1") #, ftattackmod="-4", tfattackmod="-4")
            self.addBorder(original_territory_id, upsidedown_territory_id, direction="One-way", borderType="View Only") #, ftattackmod="-4", tfattackmod="-4")

        # add vision borders between upside-down territories and the neighbors of the parallel original territories
        for original_territory_id, upsidedown_territory_id in self.territory_id_map.items():
            for neighbor in self.getNeighborIDsFromID(original_territory_id):
                neighbor = str(neighbor).strip()
                self.addBorder(upsidedown_territory_id, neighbor, direction="One-way", borderType="View Only") #, ftattackmod="-4", tfattackmod="-4")


# main entry point
if __name__ == "__main__":
    theUpsideDownMap = TheUpsideDownMap()
    theUpsideDownMap.create_xml(r"C:\Users\paul\Desktop\wargear development\The Upside Down\The Upside Down 3-8.original.xml")
    theUpsideDownMap.save_map_to_file(r"C:\Users\paul\Desktop\wargear development\The Upside Down\The Upside Down 3-8.xml")


# TODO
# more purple options...

####### need to set by hand ###########
# set team unit transfer on
# cards to 4,5,6,7,
# set fog of war to medium
# set fortifies to 8.
# set dice to only 4 sides
# set reserve to unlimited


#  3 different gameplay scenarios:
#
# 1) "Don't get trapped" - this one basically.
# 2) "Place anywhere" - you can place in the upside down. Probably remove all the +1/attack in the USD, since units are no longer rare there. Maybe the USD also starts randomly populated? Maybe not.
# 3) "abandon" - Not sure yet. Probably same as #1, but with abandon. Maybe some other tweaks like less fortifies?
#
#
# 2&3 both solve the "problem" of getting trapped in the USD, and #1 warns you explicitly.
#
# Going to take some work and testing to get 3 different scenarios balanced & fun... Might be a while, because I am trying to plan a trip to Italy right now and that is taking all my free time. So I'll probably keep playing test games on this scenario until I have time to try a new one - just to see how it evolves as we all figure out the gameplay.

# fog map from motts - https://chatgpt.com/s/m_69867ef0f8a481919d640d818e276cb1

# cards from motts -

# need to give later players a bonus to balance.

#  all USD & RSU continent bonuses are # territories /3 instead of # territories /2


#  There are three things you can do in the USD. Expand to get continent bonuses, attack back to the RSU at +1, spy on the RSU since you get extra vision borders.
#
# So I think lots of uses for the USD units, the problem is you just don't get that many at first. It takes a few turns for them to build up.
#
# You start on the RSU. Continents in both the RSU and USD work the same as normal (1/2 # of territories rounded up + the super continent is worth the # of continents in it).
#
# Hordes territories in the RSU give you units in the USD. If you don't control the parallel territory, you gain control. If you already have control you get 2 units. (hope that made sense). This is called opening a gate to the USD.
#
# You cannot place units on the USD, and can't attack the USD directly from the RSU (only via a hordes-gate). Territories in the USD attack each other at +1 and can attack back to the RSU also at +1.
