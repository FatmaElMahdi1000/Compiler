


import {DefinitionsOutputSchema, LexicalDefinition} from "@/src/modules/lexicaldefinitions/domain/lexicalDefinition.ts";
import {definitionsRepo} from "@/src/modules/lexicaldefinitions/application/definistions-repo.ts";



//will pass the infrastructure repo to this service: Dependency injection
export class LexicalDefinitionService
{
    //service injected with application Repo - never depends on the implementation only the interface  :

    constructor(readonly def :definitionsRepo)
    {

    }
    async addDefinition(definition: LexicalDefinition): Promise<void>
    {
        return this.def.addLexicalDefinition(definition);
    }

    //get all records from Lexical Definition table:
    async getDefinitions(): Promise<DefinitionsOutputSchema[]>
    {
        return this.def.getLexicalDefinitions();
    }

    //Remove a record from Lexical Definition table:
    async removeLexicalDefinition(lexemeId: string): Promise<boolean>
    {
        return this.def.removeLexicalDefinition(lexemeId);
    }





}