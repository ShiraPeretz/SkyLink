from . import models, database

# יוצרים את הטבלאות (users, bookings, events בלבד)
models.Base.metadata.create_all(bind=database.engine)
