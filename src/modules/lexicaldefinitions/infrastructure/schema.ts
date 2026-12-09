import {pgTable, text, number , uuid, unique } from 'drizzle-orm/pg-core'
import z from 'zod'
//•	The database table lexical_definitions stores
// the language's predefined lexemes (keywords, operators, separators) for display; it is not the symbol table of a submitted program


//The categories Zod enum (z.enum([...])) helps with type safety, runtime validation, and UI/compiler consistency across your codebase:
export const categories = z.enum(
    ['KEYWORD',
        'IDENTIFIER',
        'INTEGER_LITERAL',
        'FLOAT_LITERAL',
        'STRING_LITERAL',
        'ARITHMETIC_OPERATOR',
        'RELATIONAL_OPERATOR',
        'LOGICAL_OPERATOR',
        'ASSIGNMENT_OPERATOR',
        'SEPARATOR',
        'DELIMITER',
        'COMMENT',]
);

export type LexicalCategory = z.infer< typeof categories>;

export const lexicalDefinitions =
    pgTable('lexical_definitions',
    {
        id: uuid('id').primaryKey(),
        name: text('name').notNull(),
        category: text('category').$type<LexicalCategory>().notNull(),
        example: text('example').notNull()
    },

    (t) =>
        [unique("DeclaredType__Example").on(t.category, t.example),


        ]
)

//Seeding the table with baseline  C Subset

export const initialDefinitions = array<
    {

        

    }

    >








