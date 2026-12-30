import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from services import data_service
from services import inventory_service as svc

class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.p=Path(self.temp.name)
        self.patch=patch.object(data_service,"DATA_DIR",self.p)
        self.patch.start()
        data_service.load_all()
        self.cat=svc.add_entity("categories",{"category_name":"Electronics","description":"Devices"})
        self.sup=svc.add_entity("suppliers",{"supplier_name":"Acme","contact_person":"Ali","phone":"0300","email":"a@b.com","address":"Lahore"})
        self.prod=svc.add_entity("products",{"product_name":"Mouse","category_id":self.cat["category_id"],"supplier_id":self.sup["supplier_id"],"purchase_price":500,"selling_price":800,"quantity":10,"reorder_level":2})
    def tearDown(self):
        self.patch.stop(); self.temp.cleanup()
    def test_01_create_category(self): self.assertEqual(len(data_service.load_all()["categories"]),1)
    def test_02_create_supplier(self): self.assertEqual(len(data_service.load_all()["suppliers"]),1)
    def test_03_create_product_foreign_keys(self): self.assertEqual(self.prod["category_id"],self.cat["category_id"])
    def test_04_duplicate_category_rejected(self):
        with self.assertRaises(svc.InventoryError): svc.add_entity("categories",{"category_name":"electronics"})
    def test_05_invalid_category_fk_rejected(self):
        with self.assertRaises(svc.InventoryError): svc.add_entity("products",{"product_name":"X","category_id":"bad","supplier_id":self.sup["supplier_id"],"purchase_price":1,"selling_price":2,"quantity":1})
    def test_06_category_delete_restricted(self):
        with self.assertRaises(svc.InventoryError): svc.delete_entity("categories",self.cat["category_id"])
    def test_07_purchase_increases_stock(self):
        svc.create_purchase({"supplier_id":self.sup["supplier_id"],"items":[{"product_id":self.prod["product_id"],"quantity":5,"unit_cost":450}]})
        self.assertEqual(svc.list_entity("products")[0]["quantity"],15)
    def test_08_purchase_creates_in_movement(self):
        svc.create_purchase({"supplier_id":self.sup["supplier_id"],"items":[{"product_id":self.prod["product_id"],"quantity":2,"unit_cost":450}]})
        self.assertEqual(data_service.load_all()["stock_movements"][0]["movement_type"],"IN")
    def test_09_sale_decreases_stock(self):
        svc.create_sale({"customer_name":"Customer","items":[{"product_id":self.prod["product_id"],"quantity":3}]})
        self.assertEqual(svc.list_entity("products")[0]["quantity"],7)
    def test_10_insufficient_stock_rejected(self):
        with self.assertRaises(svc.InventoryError): svc.create_sale({"customer_name":"X","items":[{"product_id":self.prod["product_id"],"quantity":99}]})
        self.assertEqual(svc.list_entity("products")[0]["quantity"],10)
    def test_11_sale_creates_out_movement(self):
        svc.create_sale({"customer_name":"X","items":[{"product_id":self.prod["product_id"],"quantity":1}]})
        self.assertEqual(data_service.load_all()["stock_movements"][0]["movement_type"],"OUT")
    def test_12_manual_adjustment_records_reason(self):
        svc.adjust_stock({"product_id":self.prod["product_id"],"quantity":2,"direction":"increase","reason":"Count correction"})
        self.assertEqual(data_service.load_all()["stock_movements"][0]["reason"],"Count correction")
    def test_13_join_report_resolves_names(self):
        self.assertEqual(svc.joined_reports()["products"][0]["category_name"],"Electronics")
    def test_14_filter_low_stock(self):
        svc.adjust_stock({"product_id":self.prod["product_id"],"quantity":9,"direction":"decrease","reason":"Correction"})
        self.assertEqual(len(svc.list_entity("products",{"stock":"low"})),1)
    def test_15_product_transaction_relationship_query(self):
        svc.create_sale({"customer_name":"X","items":[{"product_id":self.prod["product_id"],"quantity":1}]})
        result=svc.relationship_query("product_transactions",self.prod["product_id"])
        self.assertEqual(len(result["sales"]),1)
    def test_16_product_delete_restricted_after_stock_movement(self):
        svc.adjust_stock({"product_id":self.prod["product_id"],"quantity":1,"direction":"increase","reason":"Count"})
        with self.assertRaises(svc.InventoryError): svc.delete_entity("products",self.prod["product_id"])
    def test_17_product_can_be_created_without_supplier(self):
        product=svc.add_entity("products",{"product_name":"USB Cable","category_id":self.cat["category_id"],"supplier_id":"","purchase_price":100,"selling_price":200,"quantity":5,"reorder_level":1})
        self.assertEqual(product["supplier_id"],"")

if __name__=="__main__": unittest.main()
