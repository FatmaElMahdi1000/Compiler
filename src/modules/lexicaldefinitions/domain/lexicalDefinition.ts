import {z} from 'zod';
import {categories, LexicalCategory} from "@/src/modules/lexicaldefinitions/infrastructure/schema.ts";
import { InferSelectModel } from 'drizzle-orm';


//Validate what the User is going to insert/ the user's input of any new Schema =LIKE: DTO in java :
export const lexicalDefinitionSchema =

    z.strictObject(
    {
        lexeme: z.string().min(1).trim(),
        category: categories, //z.enum()
        example: z.string().trim().optional().nullable() //can be null
    });

export type LexicalDefinition = z.infer<typeof lexicalDefinitionSchema>;


//For Returning Data: better using interface/type in some case

export interface LexicalOutputSchema
{
    id: string;
    lexeme: string;
    category: LexicalCategory; //type of z.enum()
    example?: string | null | undefined; //?means optional
}

//for retrieving all data  we do not need an interface, can use a type of db schema
export type DefinitionsOutputSchema = InferSelectModel<typeof lexicalDefinitions>

