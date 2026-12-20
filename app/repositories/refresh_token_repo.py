from sqlalchemy.orm import Session

from app.models import RefreshToken


def get_by_hash(db:Session,token_hash:str)->RefreshToken | None:
    return db.query(RefreshToken).filter(RefreshToken.token_hash==token_hash).first()

def revoke_all_for_user(db:Session,user_id:int)->None:
    db.query(RefreshToken).filter(
        RefreshToken.user_id==user_id,
        RefreshToken.revoked==False
    ).update({"revoked":True})
    db.commit()

def rotate(db:Session,old_row:RefreshToken,new_row:RefreshToken)->None:
    db.add(new_row)
    db.flush()
    old_row.revoked=True
    old_row.replaced_by_id=new_row.id
    db.commit()

def revoke_one(db:Session,row:RefreshToken)->None:
    row.revoked=True
    db.commit()