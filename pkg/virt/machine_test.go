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

package virt

import "testing"

func TestMakeDrivesOmitsEmptyDataImage(t *testing.T) {
	drives := makeDrives(
		"/celestial",
		"/celestial/overlay.ext4",
		&machine{diskimage: "stream.img"},
	)

	if len(drives) != 2 {
		t.Fatalf("got %d drives, want 2", len(drives))
	}
	if *drives[0].DriveID != "root" || *drives[1].DriveID != "overlay" {
		t.Fatalf("unexpected drive order: %#v", drives)
	}
}

func TestMakeDrivesAddsReadOnlyDataset(t *testing.T) {
	drives := makeDrives(
		"/celestial",
		"/celestial/overlay.ext4",
		&machine{diskimage: "stream.img", dataimage: "dataset.img"},
	)

	if len(drives) != 3 {
		t.Fatalf("got %d drives, want 3", len(drives))
	}
	dataset := drives[2]
	if *dataset.DriveID != "dataset" ||
		!*dataset.IsReadOnly ||
		*dataset.IsRootDevice ||
		*dataset.PathOnHost != "/celestial/dataset.img" {
		t.Fatalf("unexpected dataset drive: %#v", dataset)
	}
}
