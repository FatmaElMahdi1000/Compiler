import {db } from 'src/db/client.ts'


//createService: passed to it "appRepo = instance of repo's infra implementation"  > passed to it > db

import {definitionsRepo} from "@/src/modules/lexicaldefinitions/application/definistions-repo.ts";
import {definitionsRepoImpl} from "@/src/modules/lexicaldefinitions/infrastructure/LexicalDefinition-Drizzle-Repo.ts";
import {LexicalDefinitionService} from "@/src/modules/lexicaldefinitions/application/definitions-service.ts";
import {createDefinitionHandler} from "@/src/modules/lexicaldefinitions/http/handler.ts";

export function createDefinitionService(defRepo: definitionsRepo = new definitionsRepoImpl(db) )
{
    return new LexicalDefinitionService(defRepo);
}

//create definitionHttp passed to it service> repo's infra implementation  > passed to it > db
export const definitionHTTP = createDefinitionHandler(new LexicalDefinitionService(new definitionsRepoImpl(db)));