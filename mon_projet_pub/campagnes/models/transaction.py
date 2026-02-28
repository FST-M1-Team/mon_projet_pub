from sqlalchemy import Column, String, Numeric, DateTime, Enum, event
from sqlalchemy.orm import declarative_base, validates
from datetime import datetime
import uuid

Base = declarative_base()

class Transaction(Base):
    __tablename__ = 'transactions'

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    status = Column(Enum('PENDING', 'COMPLETED', 'FAILED'), default='PENDING')
    amount_fiat = Column(Numeric(15, 2), nullable=False)
    commission_amount = Column(Numeric(15, 2), nullable=False)
    net_amount = Column(Numeric(15, 2), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    @validates('amount_fiat', 'commission_amount', 'net_amount')
    def validate_double_entry(self, key, value):
        # Vérification de la cohérence mathématique avant sauvegarde
        if self.amount_fiat and self.commission_amount and self.net_amount:
            if self.amount_fiat - self.commission_amount != self.net_amount:
                raise ValueError("Incohérence financière : Brut - Commission != Net")
        return value

# Sécurité d'Immuabilité (Trigger applicatif)
@event.listens_for(Transaction, "before_update")
def block_updates_on_completed(mapper, connection, target):
    if target.status == 'COMPLETED':
        raise PermissionError("Action interdite : Une transaction complétée est immuable.")
