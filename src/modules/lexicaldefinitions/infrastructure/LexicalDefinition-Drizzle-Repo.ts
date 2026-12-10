import {lexicalDefinitions} from "@/src/modules/lexicaldefinitions/infrastructure/schema.ts";
import {definitionsRepo} from "@/src/modules/lexicaldefinitions/application/definistions-repo.ts";
import {db} from 'src/db/client.ts';
import {DefinitionsOutputSchema, LexicalDefinition} from "@/src/modules/lexicaldefinitions/domain/lexicalDefinition.ts";
import {AppError} from 'src/shared/http/commonErrors.ts'
import {and, eq, isNull} from 'drizzle-orm';

export type dataBase = typeof db;


//Lexeme exists: app error

export const Duplication = () => new AppError(409, "lexeme exists","Lexical definition already exists");

//interface implementation
//NOTE: In TypeScript classes, you do not write async function or omit the colon before Promise<void>:

export class definitionsRepoImpl implements definitionsRepo
{
    //pass db to the constructor
    //SUPER IMPORTANT: Important change from your current file: do not use
    // imported DbInstance directly. Pass db through the constructor. That is exactly how the feature tests supply the throwaway test database.

    constructor(private readonly Db: dataBase)
    {}

    async addLexicalDefinition(definition: LexicalDefinition): Promise<void>
        {
            //Example condition  Drizzle's eq() expects a non-null value, so I added ternary to check if there's a null value first
            const exampleCondition =

                definition.example == null? isNull(lexicalDefinitions.example) : eq(lexicalDefinitions.example, definition.example);

            //making sure the definition is not in lexeme is not in the table before adding
            //only returning an id
            const [lexemeExists] = await this.Db
                .select({ id: lexicalDefinitions.id })
                .from(lexicalDefinitions)
                .where(
                    and(
                        eq(lexicalDefinitions.lexeme, definition.lexeme),
                        exampleCondition
                    )
                )
                .limit(1);
            //already exists: app error
            if(lexemeExists)
            {
                throw Duplication();
            }
            //insert validated lexeme info

            await this.Db.insert(lexicalDefinitions).values(definition);
            //else the table has never stored this new lexeme and can be stored:
            //Inserting the validated object using Drizzle
        }



    async getLexicalDefinitions(): Promise<DefinitionsOutputSchema[]>
    {
        //In Drizzle, select() without specifying columns returns all columns from all matching rows.
        return this.Db.select().from(lexicalDefinitions);

    }

    async removeLexicalDefinition(lexemeId: string): Promise<boolean>
    {
        //find the lexeme by Id:
        //.returning() to check whether the database actually deleted a record.
        const deletedLexeme =
            await this.Db.delete(lexicalDefinitions)
                .where(eq(lexicalDefinitions.id,lexemeId))
                .returning({id: lexicalDefinitions.id})

        if(deletedLexeme.length === 0)
        {
            return false;
        }
        else
        {
            return true;
        }

    }




}