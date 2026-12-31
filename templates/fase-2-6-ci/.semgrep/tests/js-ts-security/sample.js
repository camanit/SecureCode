import https from "node:https";
import { exec, execFile } from "node:child_process";

export function testJs(userInput) {
  // ruleid: js-eval-or-new-function
  eval(userInput);

  // ruleid: node-child-process-exec-var
  exec("ls " + userInput);

  // ok: node-child-process-exec-var
  execFile("ls", ["-la"]);

  // ruleid: node-tls-reject-unauthorized-false
  const agent = new https.Agent({ rejectUnauthorized: false });
  return agent;
}
