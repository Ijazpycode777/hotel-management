PAKISTAN_PROVINCES = {
    "Punjab": [
        "Lahore", "Faisalabad", "Rawalpindi", "Multan", "Gujranwala",
        "Sialkot", "Bahawalpur", "Sargodha", "Sahiwal", "DG Khan",
        "Gujrat", "Jhang", "Kasur", "Okara", "Rahim Yar Khan",
        "Muzaffargarh", "Sheikhupura", "Layyah", "Chiniot", "Toba Tek Singh",
        "Khanewal", "Vehari", "Nankana Sahib", "Mandi Bahauddin", "Hafizabad",
        "Attock", "Jhelum", "Chakwal", "Khushab", "Mianwali", "Bhakkar",
        "Lodhran", "Pakpattan", "Wazirabad", "Kamoke", "Muridke", "Shorkot",
    ],
    "Sindh": [
        "Karachi", "Hyderabad", "Sukkur", "Larkana", "Nawabshah",
        "Mirpurkhas", "Jacobabad", "Shikarpur", "Thatta", "Dadu",
        "Khairpur", "Badin", "Tharparkar", "Umerkot", "Ghotki",
        "Naushahro Feroze", "Qambar Shahdadkot", "Matiari", "Tando Allahyar",
        "Tando Muhammad Khan", "Sujawal", "Jamshoro", "Kashmore", "Kandhkot",
    ],
    "Khyber Pakhtunkhwa": [
        "Peshawar", "Abbottabad", "Mardan", "Mingora (Swat)", "Kohat",
        "Haripur", "Mansehra", "Nowshera", "Dera Ismail Khan", "Bannu",
        "Swabi", "Charsadda", "Timergara (Dir)", "Chitral", "Battagram",
        "Kohistan", "Shangla", "Buner", "Hangu", "Tank",
        "Lakki Marwat", "Peshawar (Rural)", "Malakand", "Swat (Rural)",
    ],
    "Balochistan": [
        "Quetta", "Gwadar", "Turbat", "Khuzdar", "Chaman",
        "Sibi", "Zhob", "Dera Murad Jamali", "Nasirabad", "Hub",
        "Kalat", "Mastung", "Kharan", "Panjgur", "Lasbela",
        "Awaran", "Jiwani", "Pasni", "Ormara", "Barkhan",
        "Musakhel", "Loralai", "Ziarat", "Pishin", "Killa Saifullah",
    ],
    "Islamabad Capital Territory": [
        "Islamabad",
    ],
    "Azad Jammu & Kashmir": [
        "Muzaffarabad", "Mirpur", "Rawalakot", "Kotli", "Bagh",
        "Sudhanoti", "Hattian Bala", "Haveli", "Neelum", "Poonch",
    ],
    "Gilgit-Baltistan": [
        "Gilgit", "Skardu", "Hunza", "Diamer (Chilas)", "Ghizer",
        "Ghanche", "Shigar", "Astore", "Nagar", "Kharmang",
    ],
}


def get_provinces():
    """Return list of province names."""
    return list(PAKISTAN_PROVINCES.keys())


def get_cities(province: str):
    """Return list of cities for a given province."""
    return PAKISTAN_PROVINCES.get(province, [])
