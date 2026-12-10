import {LexicalDefinitionService} from "@/src/modules/lexicaldefinitions/application/definitions-service.ts";
import {

    lexicalDefinitionSchema
} from "@/src/modules/lexicaldefinitions/domain/lexicalDefinition.ts";
import {AppError} from "@/src/shared/http/commonErrors.ts";




//Rest controller
//factory function that includes other subfunctions,
//passed to this function the service class
//takes request and return a response
//NOTE: Whether the request comes from a web frontend, another client, or Postman, the API should receive the data as JSON (application/json).

export const json = (body: unknown, status: number) =>
new Response(JSON.stringify(body), {status, headers: {"Content-Type": "application/json"}});


export function createDefinitionHandler(defService: LexicalDefinitionService)
{
    //subfunction: adding def
    async function addDef(Req: Request): Promise<Response>
    {
        try
        {
            //req.json() reads the request stream and parses its JSON content.
            const body: unknown = await Req.json();

            // Validate using the Zod schema not the inferred tyoe of it.(runtime validator)
            const result = lexicalDefinitionSchema.safeParse(body);

            //not following the schema: invalid
            if(!result.success)
            {
                return json(
                    {
                        error: "Invalid lexical definition",
                        details: result.error.issues //from zod: error.issues
                    },
                    400
                )
            }
            //- 201 Created: The request successfully created a new resource (your lexical definition).
            // - 200 OK: The request succeeded, but it doesn't necessarily mean a new resource was created.
            await defService.addDefinition(result.data);

            return json(
                //body: unknown
                {
                    message: "Lexical definition added successfully"
                }
                ,
                //status
                200
            )

            //Pass the validated data to the service

        }
        catch(err)
        {
            if(err instanceof(AppError))
            {

                return json(
                    {
                        code:err.code,
                        message:err.message,
                    },
                    500
                )
            }
            //print the error to the console to trace
            console.log(err);

                return json(
                    {
                        error: "Internal server error"
                    },
                    500
                )
        }

    }

    async function getDefinitions(): Promise<Response>
    {
        try {
            //retrieving all data
            const allDefinitions = await defService.getDefinitions();

            return json(
                {
                    //body: unknown
                    allDefinitions
                },
                200
            );

        }
        catch(err)
        {
            if(err instanceof(AppError))
            {

                return json(
                    {
                        code:err.code,
                        message:err.message,
                    },
                    500
                )
            }
            //print the error to the console to trace
            console.log(err);

            return json(
                {
                    error: "Internal server error"
                },
                500
            )
        }

        }


        //request/ response: id can be passed in the url: (lexemeId: string) , needs to return string a message that the
    //record deleted
    async function removeLexicalDefinition(Req: Request): Promise<Response>
    {
        try
        {
            //takes the id from the search param
            const url = new URL(Req.url);
            const id = url.searchParams.get("id")?? '';
            const deletedLexeme= await defService.removeLexicalDefinition(id);

            if(deletedLexeme) //true??
            {
                return json({

                    message: "Lexical definition removed successfully"
                },
                    200)

            }
            else //false?
            {
                return json(
                    {
                        message: "Lexical definition is not in the list"
                    },
                    404
                )
            }
        }
        catch(err)
        {
            if(err instanceof(AppError))
            {
                return json(
                    {
                        code:err.code,
                        message:err.message,
                    },
                    500
                )
            }
            console.log(err);
            return json(
                {
                    error: "Internal server error"
                },
                500
            )

        }

    }




    return {addDef, getDefinitions, removeLexicalDefinition, }
}