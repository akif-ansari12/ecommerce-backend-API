# ShopEase – E-Commerce Web Application

ShopEase is a Django-based e-commerce application with separate Buyer and Seller roles. Buyers can browse products, manage their cart and place orders, while sellers can manage their own products.

## Features

- User registration and login.
- Buyer and Seller role-based access.
- JWT authentication using SimpleJWT.
- Product listing and seller product management.
- Add, update and remove cart items.
- Place orders and view order history.
- Order details and cancellation through the storefront.
- Product reviews.
- Cash on Delivery through the storefront.
- Razorpay payment creation and signature verification APIs.
- PostgreSQL database integration.

## Tech Stack

- Python
- Django
- Django REST Framework
- PostgreSQL
- SimpleJWT
- HTML, CSS
- Razorpay SDK
- Postman
- Git and GitHub

## Project Structure

```text
ecommerce_backend/
├── accounts/
├── products/
├── cart/
├── orders/
├── payments/
├── reviews/
├── core/
├── storefront/
│   ├── templates/
│   └── static/
├── manage.py
├── requirements.txt
└── README.md
```

## API Documentation

Local Base URL: `http://127.0.0.1:8000`

### Authentication – `/api/auth/`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/` | Register user |
| POST | `/api/auth/login/` | Login and get JWT tokens |

Register request:

```json
{
  "username": "buyer_demo",
  "email": "buyer@example.com",
  "password": "your_password",
  "role": "buyer"
}
```

Allowed roles: `buyer`, `seller`.

Login request:

```json
{
  "username": "buyer_demo",
  "password": "your_password"
}
```

Login response contains `access` and `refresh` tokens.

### Products – `/api/products/`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/products/` | List products |
| POST | `/api/products/` | Create product |
| GET | `/api/products/{id}/` | Product details |
| PUT | `/api/products/{id}/` | Update product |
| PATCH | `/api/products/{id}/` | Partial update |
| DELETE | `/api/products/{id}/` | Delete product |

Product request:

```json
{
  "name": "Demo Product",
  "description": "Product description",
  "price": 499.0
}
```

Only sellers can create, update or delete products. The logged-in seller is automatically assigned when creating a product. Sellers see their own products; other authenticated users can see the product list.

### Cart – `/api/cart/`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/cart/add/` | Add product to cart |
| GET | `/api/cart/view/` | View cart |
| POST | `/api/cart/update/` | Update quantity or remove item |

Add to cart:

```json
{
  "product_id": 1,
  "quantity": 2
}
```

Update quantity:

```json
{
  "item_id": 1,
  "quantity": 3
}
```

Set quantity to `0` or less to remove the cart item.

### Orders – `/api/orders/`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/orders/place/` | Place order from cart |
| GET | `/api/orders/history/` | View order history |
| GET | `/api/orders/{order_id}/` | View order details |

The place-order API calculates the total, creates order items and clears the cart.

### Payments – `/api/payments/`

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/payments/create/` | Create Razorpay order |
| POST | `/api/payments/verify/` | Verify payment signature |

Create payment request:

```json
{
  "order_id": 1
}
```

Verify payment request:

```json
{
  "razorpay_order_id": "order_example",
  "razorpay_payment_id": "pay_example",
  "razorpay_signature": "signature_example"
}
```

Valid Razorpay credentials and actual payment details are required for successful gateway testing.

### Reviews – `/api/reviews/reviews/`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/reviews/reviews/` | List reviews |
| POST | `/api/reviews/reviews/` | Create review |
| GET | `/api/reviews/reviews/{id}/` | Retrieve review |
| PUT/PATCH | `/api/reviews/reviews/{id}/` | Update review |
| DELETE | `/api/reviews/reviews/{id}/` | Delete review |

Review request:

```json
{
  "product": 1,
  "rating": 5,
  "comment": "Good product"
}
```

The logged-in user is automatically assigned as the review author.

## JWT Authentication

For protected APIs, add this request header:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Get the access token from the login API response.

## Postman API Testing

An importable Postman collection is provided:

`ShopEase_Postman_Collection.json`

Testing sequence:

1. Register a buyer and seller.
2. Login and obtain the JWT access token.
3. Create products using the seller account.
4. Browse products using an authenticated account.
5. Add products to the cart.
6. Update or remove cart items.
7. Place an order.
8. Check order history and details.
9. Create and manage product reviews.
10. Test Razorpay APIs with valid test credentials.

## Database

The application was initially developed with SQLite and later migrated to PostgreSQL.

Verified database records after migration:

| Model | Records |
|---|---:|
| Users | 3 |
| Products | 3 |
| Orders | 6 |
| Payments | 3 |

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/akif-ansari12/ecommerce-backend-API.git
cd ecommerce-backend-API
```

Create and activate a virtual environment:

```bash
python -m venv myenv
```

Windows:

```powershell
.\myenv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
DJANGO_SECRET_KEY=your_secret_key
DB_NAME=shopease_db
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

Create the PostgreSQL database:

```sql
CREATE DATABASE shopease_db;
```

Run migrations:

```bash
python manage.py migrate
```

Start the server:

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Automated Testing

Run the test suite:

```bash
python manage.py test
```

Latest verified result:

```text
Found 11 test(s).
...........
Ran 11 tests
OK
```

The current automated tests cover basic account, product, cart, order and payment model behaviour. They do not represent complete end-to-end gateway testing.

## Future Improvements

- Production deployment with PostgreSQL.
- Advanced product search and filtering.
- Improved payment and refund workflows.
- More API integration tests.
- Production security improvements.

## Author

**Akif Ansari**

- GitHub: https://github.com/akif-ansari12
- LinkedIn: https://www.linkedin.com/in/akifansari12/