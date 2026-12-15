// Package gold168 provides a local process adapter for the GOLD168 Python SDK.
// The engine is not reimplemented in Go; the caller supplies an installed CLI.
package gold168

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os/exec"
	"strconv"
)

type Client struct {
	Executable string
	Prefix     []string
}
type Result struct {
	Profile   string `json:"profile"`
	Bytes     int64  `json:"bytes"`
	Output    string `json:"output"`
	Operation string `json:"operation"`
}

func (c Client) run(operation, source, destination string, password []byte, profile int) (Result, error) {
	var result Result
	if c.Executable == "" {
		return result, fmt.Errorf("GOLD168 executable is required")
	}
	args := append([]string{}, c.Prefix...)
	args = append(args, operation, "--password-stdin")
	if operation == "encrypt" {
		if profile != 12 && profile != 20 && profile != 24 {
			return result, fmt.Errorf("invalid profile")
		}
		args = append(args, "--profile", strconv.Itoa(profile))
	}
	args = append(args, "--", source, destination)
	cmd := exec.Command(c.Executable, args...)
	cmd.Stdin = bytes.NewReader(password)
	var stderr bytes.Buffer
	cmd.Stderr = &stderr
	out, err := cmd.Output()
	if err != nil {
		return result, fmt.Errorf("GOLD168 %s failed: %w: %s", operation, err, stderr.String())
	}
	if err = json.Unmarshal(out, &result); err != nil {
		return result, fmt.Errorf("invalid GOLD168 response: %w", err)
	}
	if result.Operation != operation || result.Bytes < 0 || result.Output == "" {
		return Result{}, fmt.Errorf("invalid GOLD168 result")
	}
	return result, nil
}
func (c Client) Encrypt(source, destination string, password []byte, profile int) (Result, error) {
	return c.run("encrypt", source, destination, password, profile)
}
func (c Client) Decrypt(source, destination string, password []byte) (Result, error) {
	return c.run("decrypt", source, destination, password, 0)
}
