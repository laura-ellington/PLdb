# Since the literature data extraction method only extracted positive examples of porous liquids
# This script was used to class all candidate porous liquid entries as porous

from sqlmodel import Session, select
from db.db import engine
from models.pl_models import CandidatePorousLiquid

def update_porous_field():
    """
    Update all records in the CandidatePorousLiquid table to have porous=True
    """
    with Session(engine) as session:
        # Get all records from CandidatePorousLiquid
        statement = select(CandidatePorousLiquid)
        results = session.exec(statement).all()
        
        # Update each record
        count = 0
        for pl in results:
            pl.porous = True
            count += 1
        
        # Commit changes
        session.commit()
        
        return count

if __name__ == "__main__":
    count = update_porous_field()
    print(f"Updated {count} records in CandidatePorousLiquid table to have porous=True")
