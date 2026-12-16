import {jsonb, pgTable, text, timestamp, uuid} from 'drizzle-orm/pg-core'
import {scannerResult} from "@/src/modules/lexer/domain/lexer.ts";




//this is schema for lexer output / result only of scanning a source code :
export const lexerResult =
    pgTable("Scanner_Result",
    {
        id: uuid('id').primaryKey().defaultRandom(),
        sourceCode: text('sourceCode').notNull(),
        result: jsonb('result').$type<scannerResult>().notNull(),  //in the lexer Domain folder
        created_At: timestamp('created_At').defaultNow().notNull()
    });


//Example:
// {
//     "id": "generated-uuid",
//     "sourceCode": "int age = 20;",
//     "result": {
//     "tokens": [],
//         "symbols": [],
//         "errors": []
// },
//     "createdAt": "2026-12-11T10:00:00"
// }