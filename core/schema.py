from graphene import ObjectType, Schema

import news.schema

class Query(news.schema.Query, ObjectType):
    pass

class Mutation(news.schema.Mutation, ObjectType):
    pass

schema = Schema(query=Query, mutation=Mutation)
