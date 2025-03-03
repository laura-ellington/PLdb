import random
from sqlmodel import Session, select
from db.db import engine
from models.gem_models import Gem, GemProperties, GemTypes, GemColor, GemClarity
# from models.pl_models import Density, CandidatePorousLiquid, PorousLiquidType, PorousLiquidClass, PorousComponentType, Solvent, PorousLiquidSolvent, PorousComponent, MOFProperties, PoreSize, ParticleSize, Reference, Author, AuthorReference, Synthesis, Reactant, Catalyst, Gas, GasUptake, GasUptakeComparison, Solubility, StabilityType, Stability, ThermalProperty, ThermalPropertyType, Viscosity, GasRetention, GasRetentionMeasurementType # this import explicitly states the desired tables as later I will start adding response only classes to pl_models that don't need to be imported here

color_multiplier = {
    'D': 1.8,
    'E': 1.6,
    'G': 1.4,
    'F': 1.2,
    'H': 1,
    'I': 0.8
}


def calculate_gem_price(gem, gem_pr):
    price = 1000
    if gem.gem_type == 'Ruby':
        price = 400
    elif gem.gem_type == 'Emerald':
        price = 650

    if gem_pr.clarity == 1:
        price *= 0.75
    elif gem_pr.clarity == 3:
        price *= 1.25
    elif gem_pr.clarity == 4:
        price *= 1.5

    price = price * (gem_pr.size**3)

    if gem.gem_type == 'Diamond':
        multiplier = color_multiplier[gem_pr.color]
        price *= multiplier

    return price


def create_gem_props():
    size = random.randint(3, 70)/10
    color = random.choice(GemColor.list())
    clarity = GemClarity(random.randint(1, 4))  # Convert to proper enum value

    gemp_p = GemProperties(size=size, clarity=clarity,
                           color=color)
    return gemp_p


def create_gem(gem_p):
    type = random.choice(GemTypes.list())
    gem = Gem(price=1000, gem_properties_id=gem_p.id, gem_type=type)
    price = calculate_gem_price(gem, gem_p)
    price = round(price, 2)
    gem.price = price
    return gem


def create_gems_db():
    #gem_p = create_gem_props()
    gem_ps = [create_gem_props() for x in range(100)]
    print(gem_ps)
    with Session(engine) as session:
        session.add_all(gem_ps)
        session.commit()
        gems = [create_gem(gem_ps[x]) for x in range(100)]
        # g = create_gem(gem_p.id)
        session.add_all(gems)
        session.commit()

# def create_pc_type():
#     type = PorousComponentType(porous_component_type_name='MOF')
#     return type

def create_pc():
    pc = PorousComponent(porous_component_name="CC3")
    return pc

def create_pl(pc):
    porous = True
    pl = CandidatePorousLiquid(porous=porous, porous_component_id=pc.porous_component_id)
    return pl

def create_pl_db():
    with Session(engine) as session:
        pc = create_pc()
        session.add(pc)
        session.commit()
        pl = create_pl(pc)
        session.add(pl)
        session.commit()


# if __name__ == '__main__':
#     # create_gems_db()
#     # create_pl_db()
