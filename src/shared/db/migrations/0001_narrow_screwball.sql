CREATE TABLE "Scanner_Result" (
	"id" uuid PRIMARY KEY DEFAULT gen_random_uuid() NOT NULL,
	"sourceCode" text NOT NULL,
	"result" jsonb NOT NULL,
	"created_At" timestamp DEFAULT now() NOT NULL
);
