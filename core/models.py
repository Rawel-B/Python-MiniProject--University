from mongoengine import (
    Document, StringField, IntField, DecimalField, EmailField, ListField,
    BooleanField, DateTimeField, ReferenceField, ObjectIdField, CASCADE
)
from mongoengine import EmbeddedDocument, EmbeddedDocumentField
import datetime
import bcrypt

#<##########################################################################################################################################>#
class Stock(Document):
    TYPE_CHOICES = [
        ('raw-material', 'Raw Material'),
        ('component', 'Component'),
    ]
    LOCATION_CHOICES = [
        ('loading', 'Loading'),
        ('storage', 'Storage'),
        ('production', 'Production'),
        ('receipt', 'Receipt'),
    ]
    
    number = StringField(max_length=255)
    item = StringField(max_length=255)  # Can be a part or a finished product
    type = StringField(max_length=20, choices=TYPE_CHOICES)
    location = StringField(max_length=20, choices=LOCATION_CHOICES, null=True, blank=True)
    description = StringField()
    attribute1 = StringField(max_length=255, null=True, blank=True)
    attribute2 = StringField(max_length=255, null=True, blank=True)
    attribute3 = StringField(max_length=255, null=True, blank=True)
    attribute4 = StringField(max_length=255, null=True, blank=True)
    quantity = IntField()
    unit = StringField(max_length=50)
    
    createdAt = DateTimeField(default=datetime.datetime.utcnow)
    updatedAt = DateTimeField(auto_now=True)
    
    meta = {'collection': 'stocks'}
    
    def __str__(self):
        return self.number
#<##########################################################################################################################################>#
class Component(EmbeddedDocument):
    stockRef = StringField(primary_key=True, default=lambda: str(ObjectId()))#ReferenceField(Stock)  # Linked To Stock
    stockItem = StringField(max_length=255)
    quantityNeeded = IntField()
    notes = StringField(null=True, blank=True)

    createdAt = DateTimeField(default=datetime.datetime.utcnow)
    updatedAt = DateTimeField(auto_now=True)

    # meta = {'collection': 'stocks'}

    def __str__(self):
        return f"{self.stock_item} for {self.product.name}"
    
class Product(Document):
    CURRENCY_CHOICES = [
        ('USD', 'USD'),
        ('EUR', 'EUR'),
        ('HKD', 'HKD'),
        ('CAD', 'CAD'),
        ('GBP', 'GBP'),
    ]
    
    name = StringField(max_length=255)
    price = DecimalField(max_digits=10, decimal_places=2)
    currency = StringField(max_length=3, choices=CURRENCY_CHOICES)
    description = StringField()
    category = StringField(max_length=255)
    rating = DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    supply = IntField(null=True, blank=True)
    assemblyRequired = BooleanField(default=False)
    components = ListField(EmbeddedDocumentField(Component))
    
    createdAt = DateTimeField(default=datetime.datetime.utcnow)
    updatedAt = DateTimeField(auto_now=True)

    meta = {'collection': 'products', 'strict': False}

    def __str__(self):
        return self.name
#<##########################################################################################################################################>#
class User(Document):
    ROLE_CHOICES = [
        ('unauthorized', 'unauthorized'),
        ('manager',      'manager'),
        ('worker',       'worker'),
        ('admin',        'admin'),
    ]

    PERMISSION_CHOICES = [
        ('stocks',      'stocks'),
        ('location',    'location'),
        ('products',    'products'),
        ('dashboard',   'dashboard'),
        ('management',  'management'),
    ]
    
    #id = StringField(primary_key=True, default=lambda: str(ObjectId()))
    name         = StringField(max_length=40, required=True)
    email        = EmailField(max_length=50, unique=True, required=True)
    password     = StringField(max_length=255, required=True)
    city         = StringField(max_length=100)
    state        = StringField(max_length=100)
    country      = StringField(max_length=100)
    phoneNumber = StringField(max_length=15)
    tasks        = ListField()
    role       = StringField(choices=ROLE_CHOICES, default='unauthorized')
    permission = StringField(choices=PERMISSION_CHOICES, default='dashboard')

    createdAt   = DateTimeField(default=datetime.datetime.utcnow)
    updatedAt   = DateTimeField(default=datetime.datetime.utcnow)

    meta = {'collection': 'users'}

    @classmethod
    def create_user(cls, email, raw_password, **fields):
        hashed = bcrypt.hashpw(raw_password.encode(), bcrypt.gensalt()).decode()
        return cls(email=email, password=hashed, **fields).save()
    def check_password(self, raw_password):
        return bcrypt.checkpw(raw_password.encode(), self.password.encode())

class Ticket(Document):
    TYPE_CHOICES = [
        ('Login Issue', 'Login Issue'),
        ('Unauthorized Access', 'Unauthorized Access'),
        ('Bug Report', 'Bug Report'),
        ('Other', 'Other'),
    ]
    STATUS_CHOICES = [
        ('Open', 'Open'),
        ('In Progress', 'In Progress'),
        ('Resolved', 'Resolved'),
        ('Closed', 'Closed'),
    ]
    
    email = EmailField(max_length=255)
    subject = StringField(max_length=255)
    type = StringField(max_length=50, choices=TYPE_CHOICES, default='Other')
    status = StringField(max_length=20, choices=STATUS_CHOICES, default='Open')
    message = StringField(max_length=255)
    
    createdAt = DateTimeField(default=datetime.datetime.utcnow)
    updatedAt = DateTimeField(auto_now=True)
    
    meta = {'collection': 'tickets'}
    
    def __str__(self):
        return self.subject
#<##########################################################################################################################################>#
class Sales(Document):
    productName = StringField(max_length=255)
    productId = StringField(max_length=255)
    price = DecimalField(max_digits=10, decimal_places=2)
    quantity = IntField()
    saleDate = DateTimeField(default=datetime.datetime.utcnow)

    createdAt = DateTimeField(default=datetime.datetime.utcnow)
    updatedAt = DateTimeField(auto_now=True)

    meta = {'collection': 'sales'}

    def __str__(self):
        return self.productName
