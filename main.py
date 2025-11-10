"""
DP World Coding Challenge
Author: Neil Myers
Purpose: This program creates a single file database and presents the user with a GUI that allows
for the import of XML Transaction Request files, as well as the editing, creation and deletion of 
order records. The database is created and modified using SQLite3, and uses PyQt6 for the GUI. 
"""

import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QFileDialog,
    QMessageBox, QDialog, QLabel, QLineEdit, QTextEdit, QDialogButtonBox,
    QTabWidget, QFormLayout, QGroupBox, QScrollArea
)
from PyQt6.QtCore import Qt
from database import Database
from xml_parser import XMLParser


class OrderDetailsDialog(QDialog):
    """Dialog for viewing/editing complete order details."""
    
    def __init__(self, order_data=None, parent=None):
        super().__init__(parent)
        self.order_data = order_data or {}
        self.original_reference_num = self.order_data.get('reference_num')  # Track original for updates
        self.setWindowTitle("Order Details" if self.original_reference_num else "New Order")
        self.setModal(True)
        self.resize(700, 600)
        
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        """Initialize the dialog UI with tabs for different sections."""
        layout = QVBoxLayout()
        
        # Create tab widget
        self.tabs = QTabWidget()
        
        # Order Info Tab
        self.order_tab = QWidget()
        self.init_order_tab()
        self.tabs.addTab(self.order_tab, "Order Info")
        
        # Address Tab
        self.address_tab = QWidget()
        self.init_address_tab()
        self.tabs.addTab(self.address_tab, "Address")
        
        # Customer Tab
        self.customer_tab = QWidget()
        self.init_customer_tab()
        self.tabs.addTab(self.customer_tab, "Customer")
        
        # Order Lines Tab
        self.lines_tab = QWidget()
        self.init_lines_tab()
        self.tabs.addTab(self.lines_tab, "Order Lines")
        
        layout.addWidget(self.tabs)
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | 
            QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    def init_order_tab(self):
        """Initialize the order information tab."""
        layout = QFormLayout()
        
        self.ref_num_input = QLineEdit()
        self.seq_input = QLineEdit()
        self.country_code_input = QLineEdit()
        
        layout.addRow("Reference Number*:", self.ref_num_input)
        layout.addRow("Sequence:", self.seq_input)
        layout.addRow("Country Code:", self.country_code_input)
        
        self.order_tab.setLayout(layout)
    
    def init_address_tab(self):
        """Initialize the address tab."""
        layout = QFormLayout()
        
        self.addr_full_name = QLineEdit()
        self.addr_type = QLineEdit()
        self.addr_line1 = QLineEdit()
        self.addr_line2 = QLineEdit()
        
        layout.addRow("Full Name:", self.addr_full_name)
        layout.addRow("Address Type:", self.addr_type)
        layout.addRow("Address Line 1:", self.addr_line1)
        layout.addRow("Address Line 2:", self.addr_line2)
        
        self.address_tab.setLayout(layout)
    
    def init_customer_tab(self):
        """Initialize the customer tab."""
        layout = QFormLayout()
        
        self.cust_code = QLineEdit()
        self.cust_first_name = QLineEdit()
        self.cust_last_name = QLineEdit()
        self.cust_phone = QLineEdit()
        self.cust_email = QLineEdit()
        
        layout.addRow("Customer Code:", self.cust_code)
        layout.addRow("First Name:", self.cust_first_name)
        layout.addRow("Last Name:", self.cust_last_name)
        layout.addRow("Phone:", self.cust_phone)
        layout.addRow("Email:", self.cust_email)
        
        self.customer_tab.setLayout(layout)
    
    def init_lines_tab(self):
        """Initialize the order lines tab."""
        layout = QVBoxLayout()
        
        # Table for order lines
        self.lines_table = QTableWidget()
        self.lines_table.setColumnCount(3)
        self.lines_table.setHorizontalHeaderLabels(["Seq", "Item Number", "Description"])
        self.lines_table.setColumnWidth(0, 50)
        self.lines_table.setColumnWidth(1, 150)
        self.lines_table.setColumnWidth(2, 350)
        
        layout.addWidget(self.lines_table)
        
        # Buttons for managing lines
        btn_layout = QHBoxLayout()
        add_line_btn = QPushButton("Add Line")
        add_line_btn.clicked.connect(self.add_order_line)
        remove_line_btn = QPushButton("Remove Selected")
        remove_line_btn.clicked.connect(self.remove_order_line)
        
        btn_layout.addWidget(add_line_btn)
        btn_layout.addWidget(remove_line_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        self.lines_tab.setLayout(layout)
    
    def load_data(self):
        """Load existing order data into the form."""
        if not self.order_data:
            return
        
        # Order info
        self.ref_num_input.setText(self.order_data.get('reference_num', ''))
        self.seq_input.setText(str(self.order_data.get('seq', '')))
        self.country_code_input.setText(self.order_data.get('country_code', ''))
        
        # Address
        address = self.order_data.get('address')
        if address:
            self.addr_full_name.setText(address.get('full_name', ''))
            self.addr_type.setText(address.get('address_type', ''))
            self.addr_line1.setText(address.get('address_line1', ''))
            self.addr_line2.setText(address.get('address_line2', ''))
        
        # Customer
        customer = self.order_data.get('customer')
        if customer:
            self.cust_code.setText(customer.get('customer_code', ''))
            self.cust_first_name.setText(customer.get('first_name', ''))
            self.cust_last_name.setText(customer.get('last_name', ''))
            self.cust_phone.setText(customer.get('phone', ''))
            self.cust_email.setText(customer.get('email', ''))
        
        # Order lines
        order_lines = self.order_data.get('order_lines', [])
        self.lines_table.setRowCount(len(order_lines))
        for row, line in enumerate(order_lines):
            self.lines_table.setItem(row, 0, QTableWidgetItem(str(line.get('seq', ''))))
            self.lines_table.setItem(row, 1, QTableWidgetItem(line.get('item_num', '')))
            self.lines_table.setItem(row, 2, QTableWidgetItem(line.get('item_description', '')))
    
    def add_order_line(self):
        """Add a new empty order line."""
        row = self.lines_table.rowCount()
        self.lines_table.insertRow(row)
        self.lines_table.setItem(row, 0, QTableWidgetItem("1"))
        self.lines_table.setItem(row, 1, QTableWidgetItem(""))
        self.lines_table.setItem(row, 2, QTableWidgetItem(""))
    
    def remove_order_line(self):
        """Remove the selected order line."""
        current_row = self.lines_table.currentRow()
        if current_row >= 0:
            self.lines_table.removeRow(current_row)
    
    def get_order_data(self):
        """Collect all form data and return as a dictionary."""
        order_data = {
            'reference_num': self.ref_num_input.text().strip(),
            'seq': self.seq_input.text().strip() or None,
            'country_code': self.country_code_input.text().strip(),
            'address': {
                'full_name': self.addr_full_name.text().strip(),
                'address_type': self.addr_type.text().strip(),
                'address_line1': self.addr_line1.text().strip(),
                'address_line2': self.addr_line2.text().strip()
            },
            'customer': {
                'customer_code': self.cust_code.text().strip(),
                'first_name': self.cust_first_name.text().strip(),
                'last_name': self.cust_last_name.text().strip(),
                'phone': self.cust_phone.text().strip(),
                'email': self.cust_email.text().strip()
            },
            'order_lines': []
        }
        
        # Collect order lines
        for row in range(self.lines_table.rowCount()):
            seq_item = self.lines_table.item(row, 0)
            item_num_item = self.lines_table.item(row, 1)
            desc_item = self.lines_table.item(row, 2)
            
            line = {
                'seq': seq_item.text() if seq_item else '1',
                'item_num': item_num_item.text() if item_num_item else '',
                'item_description': desc_item.text() if desc_item else ''
            }
            order_data['order_lines'].append(line)
        
        return order_data


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Order Transaction Manager")
        self.setGeometry(100, 100, 1000, 600)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        layout = QVBoxLayout()
        central_widget.setLayout(layout)
        
        # Button layout
        button_layout = QHBoxLayout()
        
        # Import button
        self.import_btn = QPushButton("Import XML")
        self.import_btn.clicked.connect(self.import_xml)
        button_layout.addWidget(self.import_btn)
        
        # Add order button
        self.add_btn = QPushButton("New Order")
        self.add_btn.clicked.connect(self.add_order)
        button_layout.addWidget(self.add_btn)
        
        # View/Edit button
        self.edit_btn = QPushButton("View/Edit Selected")
        self.edit_btn.clicked.connect(self.edit_order)
        button_layout.addWidget(self.edit_btn)
        
        # Delete button
        self.delete_btn = QPushButton("Delete Selected")
        self.delete_btn.clicked.connect(self.delete_order)
        button_layout.addWidget(self.delete_btn)
        
        # Refresh button
        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.clicked.connect(self.load_data)
        button_layout.addWidget(self.refresh_btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        # Table widget for orders
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "Ref Number", "Country", "Customer", "Items", "Address"
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.doubleClicked.connect(self.edit_order)
        layout.addWidget(self.table)
        
        # Adjust column widths
        self.table.setColumnWidth(0, 120)
        self.table.setColumnWidth(1, 80)
        self.table.setColumnWidth(2, 180)
        self.table.setColumnWidth(3, 250)
        self.table.setColumnWidth(4, 300)
    
    def load_data(self):
        """Load data from database into the table."""
        orders = self.db.get_all_orders()
        self.table.setRowCount(len(orders))
        
        for row_idx, order in enumerate(orders):
            # Reference Number
            self.table.setItem(row_idx, 0, QTableWidgetItem(order.get('reference_num', '')))
            
            # Country Code
            self.table.setItem(row_idx, 1, QTableWidgetItem(order.get('country_code', '')))
            
            # Customer info
            customer = order.get('customer')
            if customer:
                cust_text = f"{customer.get('first_name', '')} {customer.get('last_name', '')} ({customer.get('customer_code', '')})"
            else:
                cust_text = ""
            self.table.setItem(row_idx, 2, QTableWidgetItem(cust_text))
            
            # Order lines summary
            order_lines = order.get('order_lines', [])
            items_text = f"{len(order_lines)} item(s)"
            if order_lines:
                items_text += f": {', '.join([line.get('item_num', '') for line in order_lines[:2]])}"
                if len(order_lines) > 2:
                    items_text += "..."
            self.table.setItem(row_idx, 3, QTableWidgetItem(items_text))
            
            # Address summary
            address = order.get('address')
            if address:
                addr_text = f"{address.get('full_name', '')} - {address.get('address_line1', '')}"
            else:
                addr_text = ""
            self.table.setItem(row_idx, 4, QTableWidgetItem(addr_text))
    
    def import_xml(self):
        """Import orders from an XML file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select XML File",
            "",
            "XML Files (*.xml);;All Files (*)"
        )
        
        if file_path:
            try:
                orders = XMLParser.parse_xml(file_path)
                
                if not orders:
                    QMessageBox.warning(self, "Warning", "No orders found in XML file.")
                    return
                
                # Insert orders into database
                count = 0
                skipped = 0
                errors = []
                
                for order in orders:
                    try:
                        self.db.insert_order(order)
                        count += 1
                    except ValueError as e:
                        # Duplicate reference number
                        skipped += 1
                        errors.append(f"{order['reference_num']}: {str(e)}")
                    except Exception as e:
                        skipped += 1
                        errors.append(f"{order.get('reference_num', 'Unknown')}: {str(e)}")
                
                # Show results
                message = f"Successfully imported {count} order(s)."
                if skipped > 0:
                    message += f"\n\nSkipped {skipped} order(s) due to errors:"
                    message += "\n" + "\n".join(errors[:5])  # Show first 5 errors
                    if len(errors) > 5:
                        message += f"\n... and {len(errors) - 5} more"
                
                if count > 0:
                    QMessageBox.information(self, "Import Complete", message)
                else:
                    QMessageBox.warning(self, "Import Failed", message)
                
                self.load_data()
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to import XML: {str(e)}")
    
    def add_order(self):
        """Add a new order."""
        dialog = OrderDetailsDialog(parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            order_data = dialog.get_order_data()
            if order_data['reference_num']:
                try:
                    self.db.insert_order(order_data)
                    self.load_data()
                    QMessageBox.information(self, "Success", 
                        f"Order '{order_data['reference_num']}' created successfully.")
                except ValueError as e:
                    QMessageBox.warning(self, "Duplicate Reference Number", str(e))
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to create order: {str(e)}")
            else:
                QMessageBox.warning(self, "Warning", "Reference number is required.")
    
    def edit_order(self):
        """Edit the selected order."""
        selected_rows = self.table.selectionModel().selectedRows()
        
        if not selected_rows:
            QMessageBox.warning(self, "Warning", "Please select an order to edit.")
            return
        
        row = selected_rows[0].row()
        reference_num = self.table.item(row, 0).text()
        
        # Get full order data
        order_data = self.db.get_order_by_reference(reference_num)
        
        if not order_data:
            QMessageBox.warning(self, "Error", "Order not found.")
            return
        
        dialog = OrderDetailsDialog(order_data, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_data = dialog.get_order_data()
            if updated_data['reference_num']:
                try:
                    self.db.update_order(reference_num, updated_data)
                    self.load_data()
                    QMessageBox.information(self, "Success", "Order updated successfully.")
                except ValueError as e:
                    QMessageBox.warning(self, "Duplicate Reference Number", str(e))
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to update order: {str(e)}")
            else:
                QMessageBox.warning(self, "Warning", "Reference number is required.")
    
    def delete_order(self):
        """Delete the selected order."""
        selected_rows = self.table.selectionModel().selectedRows()
        
        if not selected_rows:
            QMessageBox.warning(self, "Warning", "Please select an order to delete.")
            return
        
        row = selected_rows[0].row()
        reference_num = self.table.item(row, 0).text()
        
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete order '{reference_num}'?\n\nThis will also delete all associated address, customer, and order line data.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.db.delete_order(reference_num)
                self.load_data()
                QMessageBox.information(self, "Success", f"Order '{reference_num}' deleted successfully.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete order: {str(e)}")
    
    def closeEvent(self, event):
        """Handle window close event."""
        self.db.close()
        event.accept()


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()