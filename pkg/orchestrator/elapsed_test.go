/*
* This file is part of Celestial (https://github.com/OpenFogStack/celestial).
* Copyright (c) 2024 Tobias Pfandzelter, The OpenFogStack Team.
*
* This program is free software: you can redistribute it and/or modify
* it under the terms of the GNU General Public License as published by
* the Free Software Foundation, version 3.
*
* This program is distributed in the hope that it will be useful, but
* WITHOUT ANY WARRANTY; without even the implied warranty of
* MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
* General Public License for more details.
*
* You should have received a copy of the GNU General Public License
* along with this program. If not, see <http://www.gnu.org/licenses/>.
**/

package orchestrator

import (
	"testing"
	"time"
)

// TestElapsedStartsAtTheFirstMark checks that only the first update sets
// emulation time 0, and that there is no time before it.
func TestElapsedStartsAtTheFirstMark(t *testing.T) {
	o := New(nil)

	if _, ok := o.Elapsed(); ok {
		t.Fatal("elapsed time exists before the first update")
	}

	first := time.Now().Add(-10 * time.Second)
	o.MarkStart(first)
	o.MarkStart(time.Now())

	elapsed, ok := o.Elapsed()
	if !ok {
		t.Fatal("no elapsed time after the first update")
	}
	if elapsed < 10*time.Second || elapsed > 11*time.Second {
		t.Fatalf("elapsed time %v does not count from the first update", elapsed)
	}
}
