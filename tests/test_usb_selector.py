"""Selecoes em memoria com deteccao inteiramente simulada."""

import unittest
from unittest.mock import patch

from app import config, removable_drive_detector
from app.usb_selector import OPERATIONAL_PROFILES, UsbSelection, select_usb


class UsbSelectorTests(unittest.TestCase):
    def setUp(self):
        self.usb_path = config.USB_PATH
        self.drives = [
            {"drive": "D:\\", "label": "HP V165W", "filesystem": "FAT32"},
            {"drive": "F:\\", "label": "OUTRO", "filesystem": "exFAT"},
        ]
        mock = patch.object(removable_drive_detector, "detect_removable_drives", return_value=self.drives)
        self.detector = mock.start()
        self.addCleanup(mock.stop)

    def tearDown(self):
        self.assertEqual(config.USB_PATH, self.usb_path)

    def test_select_ssr(self):
        self.assertEqual(select_usb("D:\\", "SSR"), {
            "drive": "D:\\", "label": "HP V165W", "filesystem": "FAT32",
            "profile": "SSR", "status": "selecionado"})

    def test_select_sv_explicitly_not_first_drive(self):
        result = select_usb("F:\\", "SV")
        self.assertEqual(result["drive"], "F:\\")
        self.assertEqual(result["profile"], "SV")

    def test_other_known_profiles(self):
        self.assertEqual(set(OPERATIONAL_PROFILES), {"SSR", "SV", "GAUGA", "GAUGUINHA", "SES234"})
        for profile in ("GAUGA", "GAUGUINHA", "SES234"):
            with self.subTest(profile=profile):
                self.assertEqual(select_usb("F:", profile)["profile"], profile)

    def test_case_and_root_normalization(self):
        for drive in ("D:", "d:", "d:\\", "D:\\"):
            for profile in ("ssr", "Ssr", "SSR"):
                with self.subTest(drive=drive, profile=profile):
                    result = select_usb(drive, profile)
                    self.assertEqual(result["drive"], "D:\\")
                    self.assertEqual(result["profile"], "SSR")

    def test_unknown_drive(self):
        with self.assertRaises(ValueError):
            select_usb("G:", "SSR")

    def test_arbitrary_paths_rejected(self):
        for drive in (None, "", ".", "D:\\pasta", "C:\\Users", "..\\D:", "D:/", " D:", "DD:"):
            with self.subTest(drive=drive), self.assertRaises(ValueError):
                select_usb(drive, "SSR")
        self.detector.assert_not_called()

    def test_unknown_or_missing_profile(self):
        for profile in (None, "", "XYZ", " SSR", "SSR ", "SS", 1):
            with self.subTest(profile=profile), self.assertRaises(ValueError):
                select_usb("D:", profile)
        with self.assertRaises(TypeError):
            select_usb("D:")
        self.detector.assert_not_called()

    def test_no_available_drive(self):
        self.detector.return_value = []
        with self.assertRaises(ValueError):
            select_usb("D:", "SSR")

    def test_detection_failure_is_propagated(self):
        self.detector.side_effect = removable_drive_detector.DriveDetectionError("Falha simulada")
        with self.assertRaises(removable_drive_detector.DriveDetectionError):
            select_usb("D:", "SSR")

    def test_optional_metadata(self):
        self.detector.return_value = [{"drive": "G:\\", "label": None, "filesystem": None}]
        result = select_usb("G:", "SES234")
        self.assertIsNone(result["label"])
        self.assertIsNone(result["filesystem"])

    def test_letter_and_label_do_not_determine_profile(self):
        for profile in OPERATIONAL_PROFILES:
            with self.subTest(profile=profile):
                self.assertEqual(select_usb("D:", profile)["profile"], profile)
        self.assertEqual(self.drives[0]["label"], "HP V165W")
        self.assertNotIn("profile", self.drives[0])

    def test_current_detection_is_used_every_time(self):
        self.detector.side_effect = [self.drives, []]
        selection = UsbSelection()
        selection.select_usb("D:", "SSR")
        with self.assertRaises(ValueError):
            selection.select_usb("D:", "SSR")
        self.assertEqual(self.detector.call_count, 2)

    def test_multiple_associations(self):
        selection = UsbSelection()
        selection.select_usb("F:", "SV")
        selection.select_usb("D:", "SSR")
        self.assertEqual([(item["drive"], item["profile"]) for item in selection.associations],
                         [("D:\\", "SSR"), ("F:\\", "SV")])

    def test_conflicting_profiles_rejected_without_mutation(self):
        selection = UsbSelection()
        selection.select_usb("D:", "SSR")
        before = selection.associations
        with self.assertRaises(ValueError):
            selection.select_usb("d:\\", "SV")
        self.assertEqual(selection.associations, before)
        selection.select_usb("d:", "ssr")
        self.assertEqual(selection.associations, before)

    def test_returned_data_cannot_bypass_conflict_check(self):
        selection = UsbSelection()
        result = selection.select_usb("D:", "SSR")
        result["profile"] = "SV"
        selection.associations[0]["profile"] = "SV"
        self.assertEqual(selection.associations[0]["profile"], "SSR")
        self.assertEqual(UsbSelection().associations, [])

    def test_no_file_access_or_configuration_change(self):
        with patch("builtins.open", side_effect=AssertionError("File access forbidden")), \
                patch("pathlib.Path.open", side_effect=AssertionError("File access forbidden")), \
                patch("pathlib.Path.mkdir", side_effect=AssertionError("Write forbidden")):
            selection = UsbSelection()
            selection.select_usb("D:", "SSR")
            self.assertEqual(len(selection.associations), 1)


if __name__ == "__main__":
    unittest.main()
