from django.contrib.auth.models import User
from graphene_django import DjangoObjectType
import graphene

from .models import Product

class UserType(DjangoObjectType):
    class Meta:
        model = User
        fields = ["id", "username", "email"]

class ProductType(DjangoObjectType):
    class Meta:
        model = Product
        fields = ["id", "name", "description", "price", "is_available", "user"]

class ProductUpdateInput(graphene.InputObjectType):
    id = graphene.ID(required=True)
    name = graphene.String()
    price = graphene.Decimal()
    description = graphene.String()
    is_available = graphene.Boolean()

class CreateProductMutation(graphene.Mutation):
    class Arguments:
        name = graphene.String(required=True)
        price = graphene.Decimal(required=True)
        description = graphene.String()

    product = graphene.Field(ProductType)

    def mutate(self, info, name, price, description=None):
        user = info.context.user

        if user.is_anonymous:
            raise Exception("Authentication required")

        new_product = Product(
            name=name,
            price=price,
            description=description,
            user=user
        )

        new_product.save()
        return CreateProductMutation(product=new_product)

class UpdateProductMutation(graphene.Mutation):
    class Arguments:
        input = ProductUpdateInput(required=True)

    product = graphene.Field(ProductType)
    ok = graphene.Boolean()

    def mutate(self, info, input):
        try:
            product_instance = Product.objects.get(pk=input.id)

            if product_instance.user != info.context.user:
                raise Exception("This product doesn't belong to you, and you can't change it.")
        except Product.DoesNotExist:
            return UpdateProductMutation(ok=False, product=None)

        if input.name is not None:
            product_instance.name = input.name
        if input.description is not None:
            product_instance.description = input.description
        if input.price is not None:
            product_instance.price = input.price
        if input.is_available is not None:
            product_instance.is_available = input.is_available

        product_instance.save()
        return UpdateProductMutation(ok=True, product=product_instance)

class DeleteProductMutation(graphene.Mutation):
    class Arguments:
        id = graphene.ID(required=True)

    ok = graphene.Boolean()

    def mutate(self, info, id):
        try:
            news_instance = Product.objects.get(pk=id)
            news_instance.delete()
            return DeleteProductMutation(ok=True)
        except Product.DoesNotExist:
            return DeleteProductMutation(ok=False)

class Mutation(graphene.ObjectType):
    create_product = CreateProductMutation.Field()
    update_product = UpdateProductMutation.Field()
    delete_product = DeleteProductMutation.Field()

class Query(graphene.ObjectType):
    all_products = graphene.List(ProductType, search=graphene.String())

    def resolve_all_products(self, info, search=None):
        if search:
            return Product.objects.filter(name__icontains=search).select_related('user').all()
        return Product.objects.select_related('user').all()