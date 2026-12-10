import {
    LexicalDefinition,
    lexicalDefinitionSchema,
    LexicalOutputSchema
} from 'src/modules/lexicaldefinitions/domain/lexicalDefinition.ts'


//interface(contract) implemented later by the infrastructure repo
//NOTE:  `function` and `async` are not allowed inside an interface
export interface definitionsRepo
{
    addLexicalDefinition(definition: LexicalDefinition): Promise<void>;
    getLexicalDefinitions(): Promise<LexicalOutputSchema[]>;
    removeLexicalDefinition(lexemeId: string): Promise<boolean>;

}