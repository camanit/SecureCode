package samples

import (
	"crypto/tls"
	"database/sql"
	"fmt"
	"os/exec"
)

func tlsSamples() *tls.Config {
	// ruleid: go-insecure-skip-verify
	return &tls.Config{InsecureSkipVerify: true}
}

func sqlSamples(db *sql.DB, userID string) {
	// ruleid: go-sql-string-concat
	_, _ = db.Query("SELECT * FROM users WHERE id = " + userID)

	// ruleid: go-sql-string-concat
	_, _ = db.Exec(fmt.Sprintf("DELETE FROM sessions WHERE id = %s", userID))

	// ok: go-sql-string-concat
	_, _ = db.Query("SELECT * FROM users WHERE id = $1", userID)
}

func execSamples(cmd string) {
	// ruleid: go-shell-exec-injection
	_ = exec.Command("sh", "-c", cmd)

	// ok: go-shell-exec-injection
	_ = exec.Command("ls", "-la")
}
