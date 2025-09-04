# products/tests.py
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Product
from .serializers import ProductSerializer

class ProductTests(APITestCase):
    def setUp(self):
        """
        Set up initial data for tests.
        """
        self.product1 = Product.objects.create(
            name="Laptop Pro", description="A powerful laptop",
            price=1200.00, stock_quantity=50, category="Electronics"
        )
        self.product2 = Product.objects.create(
            name="Wireless Mouse", description="An ergonomic mouse",
            price=75.50, stock_quantity=200, category="Electronics"
        )
        self.valid_payload = {
            'name': 'New Gadget',
            'description': 'A cool new gadget',
            'price': '99.99',
            'stock_quantity': 150,
            'category': 'Gadgets'
        }
        self.invalid_payload_neg_price = {
            'name': 'Faulty Gadget',
            'description': 'This should not be created',
            'price': '-50.00',
            'stock_quantity': 10,
            'category': 'Invalid'
        }



    def test_get_product_list(self):
        """
        Ensure we can retrieve a list of products.
        """
        url = reverse('product-list')
        response = self.client.get(url)
        products = Product.objects.all().order_by('-id')
        serializer = ProductSerializer(products, many=True)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, serializer.data)

    def test_get_product_detail(self):
        """
        Ensure we can retrieve a single product's details.
        """
        url = reverse('product-detail', kwargs={'pk': self.product1.pk})
        response = self.client.get(url)
        serializer = ProductSerializer(self.product1)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, serializer.data)



    def test_create_valid_product(self):
        """
        Ensure we can create a new product with valid data.
        """
        url = reverse('product-list')
        response = self.client.post(url, self.valid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 3)
        self.assertEqual(Product.objects.get(id=response.data['id']).name, 'New Gadget')

    def test_create_invalid_product_negative_price(self):
        """
        Ensure we cannot create a product with a negative price.
        """
        url = reverse('product-list')
        response = self.client.post(url, self.invalid_payload_neg_price, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('price', response.data)
        self.assertEqual(response.data['price'][0], "Price must be greater than zero.")


    def test_update_product(self):
        """
        Ensure we can update an existing product.
        """
        url = reverse('product-detail', kwargs={'pk': self.product1.pk})
        updated_data = {
            'name': 'Laptop Pro v2',
            'description': 'An even more powerful laptop',
            'price': '1350.50',
            'stock_quantity': 40,
            'category': 'High-End Electronics'
        }
        response = self.client.put(url, updated_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product1.refresh_from_db()
        self.assertEqual(self.product1.name, 'Laptop Pro v2')
        self.assertEqual(self.product1.stock_quantity, 40)


    def test_delete_product(self):
        """
        Ensure we can delete a product.
        """
        url = reverse('product-detail', kwargs={'pk': self.product1.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Product.objects.count(), 1)