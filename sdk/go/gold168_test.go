package gold168

import (
	"bytes"
	"os"
	"path/filepath"
	"testing"
)

func TestRoundTrip(t *testing.T) {
	py := os.Getenv("GOLD168_PYTHON")
	if py == "" {
		t.Skip("set GOLD168_PYTHON to interpreter with installed SDK")
	}
	d := t.TempDir()
	src := filepath.Join(d, "source")
	enc := filepath.Join(d, "file.g168")
	dst := filepath.Join(d, "restored")
	data := []byte("GOLD168 Go SDK roundtrip\x00")
	if err := os.WriteFile(src, data, 0600); err != nil {
		t.Fatal(err)
	}
	c := Client{Executable: py, Prefix: []string{"-m", "gold168"}}
	pw := []byte("generated SDK test password")
	if _, err := c.Encrypt(src, enc, pw, 24); err != nil {
		t.Fatal(err)
	}
	if _, err := c.Decrypt(enc, dst, pw); err != nil {
		t.Fatal(err)
	}
	got, err := os.ReadFile(dst)
	if err != nil || !bytes.Equal(got, data) {
		t.Fatal("roundtrip mismatch")
	}
	bad := filepath.Join(d, "bad")
	if _, err = c.Decrypt(enc, bad, []byte("wrong")); err == nil {
		t.Fatal("wrong password accepted")
	}
	if _, err = os.Stat(bad); !os.IsNotExist(err) {
		t.Fatal("unexpected output")
	}
}

func TestOptionLikePaths(t *testing.T) {
	py := os.Getenv("GOLD168_PYTHON")
	if py == "" {
		t.Skip("set GOLD168_PYTHON")
	}
	old, err := os.Getwd()
	if err != nil {
		t.Fatal(err)
	}
	if err := os.Chdir(t.TempDir()); err != nil {
		t.Fatal(err)
	}
	defer os.Chdir(old)
	if err := os.WriteFile("-source", []byte("option-like filename"), 0600); err != nil {
		t.Fatal(err)
	}
	c := Client{Executable: py, Prefix: []string{"-m", "gold168"}}
	pw := []byte("long regression password")
	if _, err := c.Encrypt("-source", "-encrypted", pw, 20); err != nil {
		t.Fatal(err)
	}
	if _, err := c.Decrypt("-encrypted", "-restored", pw); err != nil {
		t.Fatal(err)
	}
	if b, err := os.ReadFile("-restored"); err != nil || string(b) != "option-like filename" {
		t.Fatal("roundtrip mismatch", err)
	}
}
