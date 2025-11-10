import sqlite3
from typing import List, Tuple, Optional, Dict

class Database:
    """SQLite database handler for storing order transaction records."""
    
    def __init__(self, db_path: str = "orders.db"):
        self.db_path = db_path
        self.connection = None
        self.connect()
        self.create_tables()
    
    def connect(self):
        """Establish database connection."""
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        # Enable foreign keys
        self.connection.execute("PRAGMA foreign_keys = ON")
    
    def create_tables(self):
        """Create all necessary tables if they don't exist."""
        cursor = self.connection.cursor()
        
        # Customers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_code TEXT PRIMARY KEY,
                first_name TEXT,
                last_name TEXT,
                phone TEXT,
                email TEXT
            )
        """)
        
        # Orders table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                reference_num TEXT PRIMARY KEY,
                seq INTEGER,
                country_code TEXT,
                customer_code TEXT,
                FOREIGN KEY (customer_code) REFERENCES customers(customer_code) ON DELETE SET NULL
            )
        """)
        
        # Addresses table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS addresses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reference_num TEXT NOT NULL,
                full_name TEXT,
                address_type TEXT,
                address_line1 TEXT,
                address_line2 TEXT,
                FOREIGN KEY (reference_num) REFERENCES orders(reference_num) ON DELETE CASCADE
            )
        """)
        
        # Order lines table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS order_lines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reference_num TEXT NOT NULL,
                seq INTEGER,
                item_num TEXT,
                item_description TEXT,
                FOREIGN KEY (reference_num) REFERENCES orders(reference_num) ON DELETE CASCADE
            )
        """)
        
        self.connection.commit()
    
    def insert_or_update_customer(self, customer_data: Dict) -> str:
        """Insert a new customer or update if customer_code already exists."""
        cursor = self.connection.cursor()
        customer_code = customer_data.get('customer_code')
        
        if not customer_code:
            return None
        
        # Check if customer exists
        cursor.execute("SELECT customer_code FROM customers WHERE customer_code = ?", (customer_code,))
        exists = cursor.fetchone()
        
        if exists:
            # Update existing customer
            cursor.execute("""
                UPDATE customers 
                SET first_name = ?, last_name = ?, phone = ?, email = ?
                WHERE customer_code = ?
            """, (customer_data.get('first_name'), customer_data.get('last_name'),
                  customer_data.get('phone'), customer_data.get('email'), customer_code))
        else:
            # Insert new customer
            cursor.execute("""
                INSERT INTO customers (customer_code, first_name, last_name, phone, email)
                VALUES (?, ?, ?, ?, ?)
            """, (customer_code, customer_data.get('first_name'), customer_data.get('last_name'),
                  customer_data.get('phone'), customer_data.get('email')))
        
        self.connection.commit()
        return customer_code
    
    def insert_order(self, order_data: Dict) -> str:
        """Insert a complete order with all related data. Returns reference_num."""
        cursor = self.connection.cursor()
        
        reference_num = order_data['reference_num']
        
        # Check if reference number already exists
        cursor.execute("SELECT reference_num FROM orders WHERE reference_num = ?", (reference_num,))
        if cursor.fetchone():
            raise ValueError(f"Order with reference number '{reference_num}' already exists. Reference numbers must be unique.")
        
        # Insert or update customer first (if provided)
        customer_code = None
        if 'customer' in order_data and order_data['customer']:
            customer_code = self.insert_or_update_customer(order_data['customer'])
        
        # Insert order
        cursor.execute(
            "INSERT INTO orders (reference_num, seq, country_code, customer_code) VALUES (?, ?, ?, ?)",
            (reference_num, order_data.get('seq'), order_data.get('country_code'), customer_code)
        )
        
        # Insert address
        if 'address' in order_data:
            addr = order_data['address']
            cursor.execute("""
                INSERT INTO addresses (reference_num, full_name, address_type, address_line1, address_line2)
                VALUES (?, ?, ?, ?, ?)
            """, (reference_num, addr.get('full_name'), addr.get('address_type'), 
                  addr.get('address_line1'), addr.get('address_line2')))
        
        # Insert order lines
        if 'order_lines' in order_data:
            for line in order_data['order_lines']:
                cursor.execute("""
                    INSERT INTO order_lines (reference_num, seq, item_num, item_description)
                    VALUES (?, ?, ?, ?)
                """, (reference_num, line.get('seq'), line.get('item_num'), line.get('item_description')))
        
        self.connection.commit()
        return reference_num
    
    def get_all_orders(self) -> List[Dict]:
        """Retrieve all orders with their related data."""
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM orders ORDER BY reference_num")
        orders = cursor.fetchall()
        
        result = []
        for order in orders:
            order_dict = dict(order)
            reference_num = order['reference_num']
            
            # Get address
            cursor.execute("SELECT * FROM addresses WHERE reference_num = ?", (reference_num,))
            address = cursor.fetchone()
            order_dict['address'] = dict(address) if address else None
            
            # Get customer
            customer_code = order['customer_code']
            if customer_code:
                cursor.execute("SELECT * FROM customers WHERE customer_code = ?", (customer_code,))
                customer = cursor.fetchone()
                order_dict['customer'] = dict(customer) if customer else None
            else:
                order_dict['customer'] = None
            
            # Get order lines
            cursor.execute("SELECT * FROM order_lines WHERE reference_num = ?", (reference_num,))
            order_lines = cursor.fetchall()
            order_dict['order_lines'] = [dict(line) for line in order_lines]
            
            result.append(order_dict)
        
        return result
    
    def get_order_by_reference(self, reference_num: str) -> Optional[Dict]:
        """Retrieve a single order with all related data by reference number."""
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM orders WHERE reference_num = ?", (reference_num,))
        order = cursor.fetchone()
        
        if not order:
            return None
        
        order_dict = dict(order)
        
        # Get address
        cursor.execute("SELECT * FROM addresses WHERE reference_num = ?", (reference_num,))
        address = cursor.fetchone()
        order_dict['address'] = dict(address) if address else None
        
        # Get customer
        customer_code = order['customer_code']
        if customer_code:
            cursor.execute("SELECT * FROM customers WHERE customer_code = ?", (customer_code,))
            customer = cursor.fetchone()
            order_dict['customer'] = dict(customer) if customer else None
        else:
            order_dict['customer'] = None
        
        # Get order lines
        cursor.execute("SELECT * FROM order_lines WHERE reference_num = ?", (reference_num,))
        order_lines = cursor.fetchall()
        order_dict['order_lines'] = [dict(line) for line in order_lines]
        
        return order_dict
    
    def get_all_customers(self) -> List[Dict]:
        """Retrieve all customers."""
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM customers ORDER BY customer_code")
        customers = cursor.fetchall()
        return [dict(customer) for customer in customers]
    
    def get_customer_orders(self, customer_code: str) -> List[Dict]:
        """Get all orders for a specific customer."""
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM orders WHERE customer_code = ? ORDER BY reference_num", (customer_code,))
        orders = cursor.fetchall()
        
        result = []
        for order in orders:
            order_dict = dict(order)
            reference_num = order['reference_num']
            
            # Get address
            cursor.execute("SELECT * FROM addresses WHERE reference_num = ?", (reference_num,))
            address = cursor.fetchone()
            order_dict['address'] = dict(address) if address else None
            
            # Get order lines
            cursor.execute("SELECT * FROM order_lines WHERE reference_num = ?", (reference_num,))
            order_lines = cursor.fetchall()
            order_dict['order_lines'] = [dict(line) for line in order_lines]
            
            result.append(order_dict)
        
        return result
    
    def update_order(self, old_reference_num: str, order_data: Dict):
        """Update an order and all related data."""
        cursor = self.connection.cursor()
        
        new_reference_num = order_data['reference_num']
        
        # Insert or update customer first (if provided)
        customer_code = None
        if 'customer' in order_data and order_data['customer']:
            customer_code = self.insert_or_update_customer(order_data['customer'])
        
        # If reference number is changing, check that new one doesn't already exist
        if old_reference_num != new_reference_num:
            cursor.execute("SELECT reference_num FROM orders WHERE reference_num = ?", (new_reference_num,))
            if cursor.fetchone():
                raise ValueError(f"Order with reference number '{new_reference_num}' already exists. Reference numbers must be unique.")
            
            # Temporarily disable foreign keys for the update
            cursor.execute("PRAGMA foreign_keys = OFF")
            
            # Update foreign keys in related tables FIRST
            cursor.execute("UPDATE addresses SET reference_num = ? WHERE reference_num = ?", 
                          (new_reference_num, old_reference_num))
            cursor.execute("UPDATE order_lines SET reference_num = ? WHERE reference_num = ?", 
                          (new_reference_num, old_reference_num))
            
            # Then update the reference number in orders table
            cursor.execute("""
                UPDATE orders 
                SET reference_num = ?, seq = ?, country_code = ?, customer_code = ?
                WHERE reference_num = ?
            """, (new_reference_num, order_data.get('seq'), 
                  order_data.get('country_code'), customer_code, old_reference_num))
            
            # Re-enable foreign keys
            cursor.execute("PRAGMA foreign_keys = ON")
        else:
            # Just update other fields
            cursor.execute("""
                UPDATE orders 
                SET seq = ?, country_code = ?, customer_code = ?
                WHERE reference_num = ?
            """, (order_data.get('seq'), order_data.get('country_code'), customer_code, old_reference_num))
        
        # Use the new reference number for subsequent updates
        reference_num = new_reference_num
        
        # Update address
        if 'address' in order_data:
            addr = order_data['address']
            cursor.execute("""
                UPDATE addresses 
                SET full_name = ?, address_type = ?, address_line1 = ?, address_line2 = ?
                WHERE reference_num = ?
            """, (addr.get('full_name'), addr.get('address_type'),
                  addr.get('address_line1'), addr.get('address_line2'), reference_num))
        
        # Delete and re-insert order lines
        if 'order_lines' in order_data:
            cursor.execute("DELETE FROM order_lines WHERE reference_num = ?", (reference_num,))
            for line in order_data['order_lines']:
                cursor.execute("""
                    INSERT INTO order_lines (reference_num, seq, item_num, item_description)
                    VALUES (?, ?, ?, ?)
                """, (reference_num, line.get('seq'), line.get('item_num'), line.get('item_description')))
        
        self.connection.commit()
    
    def delete_order(self, reference_num: str):
        """Delete an order and all related data (cascade)."""
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM orders WHERE reference_num = ?", (reference_num,))
        self.connection.commit()
    
    def delete_customer(self, customer_code: str):
        """Delete a customer. Orders referencing this customer will have customer_code set to NULL."""
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM customers WHERE customer_code = ?", (customer_code,))
        self.connection.commit()
    
    def close(self):
        """Close the database connection."""
        if self.connection:
            self.connection.close()