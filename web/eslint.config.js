import js from "@eslint/js"
import ts from "typescript-eslint"
export default [{ignores:["dist/**","reports/**","*.mjs"]},js.configs.recommended,...ts.configs.recommended]
