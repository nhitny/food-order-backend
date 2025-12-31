import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.users.models import User
from apps.tables.models import Table
from apps.items.models import Item

def seed_data():
    print("Starting data seeding...")
    
    # Create a mock user
    user, created = User.objects.get_or_create(
        id='00000000-0000-0000-0000-000000000001',
        defaults={
            'username': 'staff1',
            'name': 'Nhân viên 1',
            'role': 'STAFF'
        }
    )
    if created:
        print(f"Created mock user: {user.name}")
    
    # Create tables
    for i in range(1, 11):
        table, created = Table.objects.get_or_create(
            name=f'Bàn {i}',
            defaults={'status': 'EMPTY'}
        )
        if created:
            print(f"Created table: {table.name}")
    
    # Create menu items
    items_data = [
        {'name': 'Hủ tiếu Nam Vang', 'price': 35000, 'type': 'FOOD'},
        {'name': 'Hủ tiếu Mỹ Tho', 'price': 35000, 'type': 'FOOD'},
        {'name': 'Bánh canh cua', 'price': 40000, 'type': 'FOOD'},
        {'name': 'Cơm tấm sườn bì chả', 'price': 45000, 'type': 'FOOD'},
        {'name': 'Trà đá', 'price': 5000, 'type': 'DRINK'},
        {'name': 'Sữa đậu nành', 'price': 10000, 'type': 'DRINK'},
        {'name': 'Cà phê đá', 'price': 15000, 'type': 'DRINK'},
        {'name': 'Nước ngọt', 'price': 12000, 'type': 'DRINK'},
        {'name': 'Thêm thịt', 'price': 10000, 'type': 'EXTRA'},
        {'name': 'Thêm trứng', 'price': 5000, 'type': 'EXTRA'},
        {'name': 'Khăn lạnh', 'price': 2000, 'type': 'EXTRA'},
    ]
    
    for item_data in items_data:
        item, created = Item.objects.get_or_create(
            name=item_data['name'],
            defaults={
                'price': item_data['price'],
                'type': item_data['type']
            }
        )
        if created:
            print(f"Created item: {item.name}")
    
    print("Seeding completed successfully!")

if __name__ == '__main__':
    seed_data()
