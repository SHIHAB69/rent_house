"""
Management command to populate Bangladesh administrative divisions, districts, and areas.
Run: python manage.py populate_bangladesh_locations
"""
from django.core.management.base import BaseCommand
from locations.models import Division, District, Area, SubArea


class Command(BaseCommand):
    help = 'Populate Bangladesh divisions, districts, thanas/areas, and sub-areas'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting to populate Bangladesh locations...'))

        # Bangladesh administrative data
        bangladesh_data = {
            "Dhaka": {
                "districts": {
                    "Dhaka": {
                        "areas": {
                            "Dhanmondi": ["Dhanmondi 2", "Dhanmondi 27", "Dhanmondi 32", "Dhanmondi 27/A", "Dhanmondi 7"],
                            "Gulshan": ["Gulshan-1", "Gulshan-2", "Gulshan Model Town"],
                            "Uttara": ["Uttara Sector-1", "Uttara Sector-2", "Uttara Sector-3", "Uttara Sector-4", "Uttara Sector-5", "Uttara Sector-6", "Uttara Sector-7", "Uttara Sector-8", "Uttara Sector-9", "Uttara Sector-10", "Uttara Sector-11", "Uttara Sector-12"],
                            "Banani": ["Banani", "Banani DOHS", "Banani Graveyard"],
                            "Mohammadpur": ["Mohammadpur", "Mohammadpur Housing", "Mohammadpur Town"],
                            "Mirpur": ["Mirpur-1", "Mirpur-2", "Mirpur-6", "Mirpur-10", "Mirpur-11", "Mirpur-12", "Mirpur-13", "Mirpur-14"],
                            "Wari": ["Wari", "Tikatuli", "Gendaria"],
                            "Ramna": ["Ramna", "Shahbagh", "New Market"],
                            "Tejgaon": ["Tejgaon", "Tejgaon Industrial Area", "Farmgate"],
                            "Motijheel": ["Motijheel", "Kotwali", "Lalbagh"],
                            "Sutrapur": ["Sutrapur", "Hazari Bagh", "Bangla Bazar"],
                            "Sabujbagh": ["Sabujbagh", "Siddique Bazar", "Islampur"],
                            "Lalbagh": ["Lalbagh", "Chawkbazar", "Nawabpur"],
                            "Kotwali": ["Kotwali", "Bakshibazar", "Armanitola"],
                            "Hazaribagh": ["Hazaribagh", "Nawabganj", "Chalkbazar"],
                            "Shyampur": ["Shyampur", "Dhanmondi", "Ramna"],
                            "Adabar": ["Adabar", "Sher-e-Bangla Nagar", "Agargaon"],
                            "Pallabi": ["Pallabi", "Mirpur DOHS"],
                            "Shah Ali": ["Shah Ali", "Mirpur Cantonment"],
                            "Kafrul": ["Kafrul", "Gabtoli", "Shyamoli"],
                            "Cantonment": ["Cantonment", "Banani", "Airport"],
                        }
                    },
                    "Gazipur": {
                        "areas": {
                            "Gazipur Sadar": ["Gazipur Sadar", "Joydebpur", "Konabari"],
                            "Kaliakair": ["Kaliakair", "Basail", "Kapasia"],
                            "Kapasia": ["Kapasia", "Sreepur"],
                            "Sreepur": ["Sreepur", "Kaliakair"],
                        }
                    },
                    "Narayanganj": {
                        "areas": {
                            "Narayanganj Sadar": ["Narayanganj Sadar", "Bandar", "Fatullah"],
                            "Bandar": ["Bandar", "Siddhirganj"],
                            "Rupganj": ["Rupganj", "Sonargaon"],
                            "Sonargaon": ["Sonargaon", "Bandar"],
                        }
                    },
                    "Narsingdi": {
                        "areas": {
                            "Narsingdi Sadar": ["Narsingdi Sadar", "Belabo", "Monohardi"],
                            "Palash": ["Palash", "Shibpur"],
                            "Shibpur": ["Shibpur", "Raipura"],
                        }
                    },
                    "Manikganj": {
                        "areas": {
                            "Manikganj Sadar": ["Manikganj Sadar", "Singair", "Shibalaya"],
                            "Saturia": ["Saturia", "Ghior"],
                        }
                    },
                    "Munshiganj": {
                        "areas": {
                            "Munshiganj Sadar": ["Munshiganj Sadar", "Sirajdikhan", "Lohajang"],
                            "Sreenagar": ["Sreenagar", "Gazaria"],
                        }
                    },
                }
            },
            "Chittagong": {
                "districts": {
                    "Chittagong": {
                        "areas": {
                            "Chittagong Sadar": ["Agrabad", "Nasirabad", "Halishahar", "Kotwali", "Double Mooring"],
                            "Hathazari": ["Hathazari", "Fatikchhari", "Raozan"],
                            "Raozan": ["Raozan", "Karnafuli"],
                            "Fatikchhari": ["Fatikchhari", "Hathazari"],
                            "Sandwip": ["Sandwip", "Sitakunda"],
                            "Sitakunda": ["Sitakunda", "Mirsharai"],
                            "Mirsharai": ["Mirsharai", "Banshkhali"],
                            "Banshkhali": ["Banshkhali", "Boalkhali"],
                            "Boalkhali": ["Boalkhali", "Anwara"],
                            "Anwara": ["Anwara", "Chandanaish"],
                            "Patiya": ["Patiya", "Chandanaish"],
                            "Lohagara": ["Lohagara", "Satkania"],
                            "Hathazari": ["Hathazari", "Raujan"],
                        }
                    },
                    "Cox's Bazar": {
                        "areas": {
                            "Cox's Bazar Sadar": ["Cox's Bazar Sadar", "Teknaf", "Ukhiya"],
                            "Teknaf": ["Teknaf", "Cox's Bazar Sadar"],
                            "Ukhiya": ["Ukhiya", "Ramu"],
                            "Ramu": ["Ramu", "Chakaria"],
                        }
                    },
                    "Comilla": {
                        "areas": {
                            "Comilla Sadar": ["Comilla Sadar", "Daudkandi", "Homna"],
                            "Chandina": ["Chandina", "Barura"],
                            "Muradnagar": ["Muradnagar", "Nangalkot"],
                            "Laksam": ["Laksam", "Meghna"],
                        }
                    },
                    "Feni": {
                        "areas": {
                            "Feni Sadar": ["Feni Sadar", "Daganbhuiyan", "Parshuram"],
                            "Sonagazi": ["Sonagazi", "Fulgazi"],
                        }
                    },
                    "Noakhali": {
                        "areas": {
                            "Noakhali Sadar": ["Noakhali Sadar", "Begumganj", "Chatkhil"],
                            "Senbagh": ["Senbagh", "Kabirhat"],
                            "Hatiya": ["Hatiya", "Subarnachar"],
                        }
                    },
                }
            },
            "Rajshahi": {
                "districts": {
                    "Rajshahi": {
                        "areas": {
                            "Rajshahi Sadar": ["Rajshahi Sadar", "Puthia", "Durgapur"],
                            "Paba": ["Paba", "Bagha"],
                            "Bagha": ["Bagha", "Charghat"],
                            "Charghat": ["Charghat", "Godagari"],
                        }
                    },
                    "Bogura": {
                        "areas": {
                            "Bogura Sadar": ["Bogura Sadar", "Shajahanpur", "Dupchanchia"],
                            "Sariakandi": ["Sariakandi", "Adamdighi"],
                            "Kahaloo": ["Kahaloo", "Nandigram"],
                        }
                    },
                    "Pabna": {
                        "areas": {
                            "Pabna Sadar": ["Pabna Sadar", "Bera", "Santhia"],
                            "Ishwardi": ["Ishwardi", "Sujanagar"],
                            "Chatmohar": ["Chatmohar", "Faridpur"],
                        }
                    },
                    "Sirajganj": {
                        "areas": {
                            "Sirajganj Sadar": ["Sirajganj Sadar", "Belkuchi", "Chauhali"],
                            "Ullahpara": ["Ullahpara", "Kazipur"],
                            "Shahjadpur": ["Shahjadpur", "Tarash"],
                        }
                    },
                    "Naogaon": {
                        "areas": {
                            "Naogaon Sadar": ["Naogaon Sadar", "Patnitala", "Dhamoirhat"],
                            "Atrai": ["Atrai", "Manda"],
                            "Mohadevpur": ["Mohadevpur", "Badalgachhi"],
                        }
                    },
                }
            },
            "Khulna": {
                "districts": {
                    "Khulna": {
                        "areas": {
                            "Khulna Sadar": ["Khulna Sadar", "Sonadanga", "Khan Jahan Ali"],
                            "Dumuria": ["Dumuria", "Batiaghata"],
                            "Dacope": ["Dacope", "Dumuria"],
                            "Dighalia": ["Dighalia", "Phultala"],
                            "Batiaghata": ["Batiaghata", "Fultala"],
                        }
                    },
                    "Jessore": {
                        "areas": {
                            "Jessore Sadar": ["Jessore Sadar", "Manirampur", "Bagherpara"],
                            "Abhaynagar": ["Abhaynagar", "Keshabpur"],
                            "Chaugachha": ["Chaugachha", "Sharsha"],
                        }
                    },
                    "Satkhira": {
                        "areas": {
                            "Satkhira Sadar": ["Satkhira Sadar", "Kaliganj", "Tala"],
                            "Assasuni": ["Assasuni", "Debhata"],
                            "Kalaroa": ["Kalaroa", "Shyamnagar"],
                        }
                    },
                    "Jhenaidah": {
                        "areas": {
                            "Jhenaidah Sadar": ["Jhenaidah Sadar", "Moheshpur", "Kotchandpur"],
                            "Shailkupa": ["Shailkupa", "Harinakunda"],
                        }
                    },
                }
            },
            "Sylhet": {
                "districts": {
                    "Sylhet": {
                        "areas": {
                            "Sylhet Sadar": ["Sylhet Sadar", "Balaganj", "Beanibazar"],
                            "Kanaighat": ["Kanaighat", "Golapganj"],
                            "Balaganj": ["Balaganj", "Osmani Nagar"],
                            "Beanibazar": ["Beanibazar", "Bishwanath"],
                            "Bishwanath": ["Bishwanath", "Balaganj"],
                            "Zakiganj": ["Zakiganj", "Kanaighat"],
                        }
                    },
                    "Moulvibazar": {
                        "areas": {
                            "Moulvibazar Sadar": ["Moulvibazar Sadar", "Sreemangal", "Kulaura"],
                            "Sreemangal": ["Sreemangal", "Kamalganj"],
                            "Rajnagar": ["Rajnagar", "Barlekha"],
                        }
                    },
                    "Habiganj": {
                        "areas": {
                            "Habiganj Sadar": ["Habiganj Sadar", "Madhabpur", "Nabiganj"],
                            "Chunarughat": ["Chunarughat", "Bahubal"],
                            "Lakhai": ["Lakhai", "Baniachong"],
                        }
                    },
                    "Sunamganj": {
                        "areas": {
                            "Sunamganj Sadar": ["Sunamganj Sadar", "Chhatak", "Jagannathpur"],
                            "Dowarabazar": ["Dowarabazar", "Tahirpur"],
                            "Bishwamvarpur": ["Bishwamvarpur", "Jamalganj"],
                        }
                    },
                }
            },
            "Barisal": {
                "districts": {
                    "Barisal": {
                        "areas": {
                            "Barisal Sadar": ["Barisal Sadar", "Bakerganj", "Babuganj"],
                            "Mehendiganj": ["Mehendiganj", "Muladi"],
                            "Hizla": ["Hizla", "Banaripara"],
                            "Agailjhara": ["Agailjhara", "Gaurnadi"],
                        }
                    },
                    "Patuakhali": {
                        "areas": {
                            "Patuakhali Sadar": ["Patuakhali Sadar", "Bauphal", "Dashmina"],
                            "Mirzaganj": ["Mirzaganj", "Galachipa"],
                            "Dumki": ["Dumki", "Rangabali"],
                        }
                    },
                    "Pirojpur": {
                        "areas": {
                            "Pirojpur Sadar": ["Pirojpur Sadar", "Nazirpur", "Bhandaria"],
                            "Mathbaria": ["Mathbaria", "Nesarabad"],
                            "Kawkhali": ["Kawkhali", "Zianagar"],
                        }
                    },
                }
            },
            "Rangpur": {
                "districts": {
                    "Rangpur": {
                        "areas": {
                            "Rangpur Sadar": ["Rangpur Sadar", "Badarganj", "Mithapukur"],
                            "Gangachara": ["Gangachara", "Kaunia"],
                            "Pirgacha": ["Pirgacha", "Taraganj"],
                            "Kaunia": ["Kaunia", "Mithapukur"],
                        }
                    },
                    "Dinajpur": {
                        "areas": {
                            "Dinajpur Sadar": ["Dinajpur Sadar", "Birganj", "Birampur"],
                            "Bochaganj": ["Bochaganj", "Chirirbandar"],
                            "Parbatipur": ["Parbatipur", "Fulbari"],
                        }
                    },
                    "Nilphamari": {
                        "areas": {
                            "Nilphamari Sadar": ["Nilphamari Sadar", "Saidpur", "Jaldhaka"],
                            "Dimla": ["Dimla", "Kishoreganj"],
                            "Domar": ["Domar", "Syedpur"],
                        }
                    },
                    "Gaibandha": {
                        "areas": {
                            "Gaibandha Sadar": ["Gaibandha Sadar", "Sundarganj", "Palashbari"],
                            "Saghata": ["Saghata", "Gobindaganj"],
                            "Phulchhari": ["Phulchhari", "Sadullapur"],
                        }
                    },
                }
            },
            "Mymensingh": {
                "districts": {
                    "Mymensingh": {
                        "areas": {
                            "Mymensingh Sadar": ["Mymensingh Sadar", "Bhaluka", "Dhobaura"],
                            "Gaffargaon": ["Gaffargaon", "Gauripur"],
                            "Ishwarganj": ["Ishwarganj", "Nandail"],
                            "Muktagachha": ["Muktagachha", "Tarakanda"],
                        }
                    },
                    "Netrokona": {
                        "areas": {
                            "Netrokona Sadar": ["Netrokona Sadar", "Barhatta", "Durgapur"],
                            "Atpara": ["Atpara", "Khaliajuri"],
                            "Kendua": ["Kendua", "Madan"],
                        }
                    },
                    "Jamalpur": {
                        "areas": {
                            "Jamalpur Sadar": ["Jamalpur Sadar", "Bakshiganj", "Dewanganj"],
                            "Islampur": ["Islampur", "Madarganj"],
                            "Sarishabari": ["Sarishabari", "Melandaha"],
                        }
                    },
                    "Sherpur": {
                        "areas": {
                            "Sherpur Sadar": ["Sherpur Sadar", "Nalitabari", "Jhenaigati"],
                            "Nakla": ["Nakla", "Sreebardi"],
                        }
                    },
                }
            },
        }

        # Counters for tracking
        division_count = 0
        district_count = 0
        area_count = 0
        subarea_count = 0

        # Populate data
        for division_name, division_data in bangladesh_data.items():
            division, created = Division.objects.get_or_create(name=division_name)
            if created:
                division_count += 1
                self.stdout.write(self.style.SUCCESS(f'Created division: {division_name}'))

            for district_name, district_data in division_data["districts"].items():
                district, created = District.objects.get_or_create(
                    name=district_name,
                    division=division
                )
                if created:
                    district_count += 1
                    self.stdout.write(self.style.SUCCESS(f'  Created district: {district_name}'))

                for area_name, sub_areas in district_data["areas"].items():
                    area, created = Area.objects.get_or_create(
                        name=area_name,
                        district=district
                    )
                    if created:
                        area_count += 1
                        self.stdout.write(self.style.SUCCESS(f'    Created area: {area_name}'))

                    for sub_area_name in sub_areas:
                        sub_area, created = SubArea.objects.get_or_create(
                            name=sub_area_name,
                            area=area
                        )
                        if created:
                            subarea_count += 1

        # Get total counts from database
        total_divisions = Division.objects.count()
        total_districts = District.objects.count()
        total_areas = Area.objects.count()
        total_subareas = SubArea.objects.count()

        self.stdout.write(self.style.SUCCESS('\n' + '='*50))
        self.stdout.write(self.style.SUCCESS('Population completed successfully!'))
        self.stdout.write(self.style.SUCCESS(f'Divisions created: {division_count}'))
        self.stdout.write(self.style.SUCCESS(f'Districts created: {district_count}'))
        self.stdout.write(self.style.SUCCESS(f'Areas/Thanas created: {area_count}'))
        self.stdout.write(self.style.SUCCESS(f'Sub-areas created: {subarea_count}'))
        self.stdout.write(self.style.SUCCESS('-'*50))
        self.stdout.write(self.style.SUCCESS('Total in Database:'))
        self.stdout.write(self.style.SUCCESS(f'Total Divisions: {total_divisions}'))
        self.stdout.write(self.style.SUCCESS(f'Total Districts: {total_districts}'))
        self.stdout.write(self.style.SUCCESS(f'Total Areas/Thanas: {total_areas}'))
        self.stdout.write(self.style.SUCCESS(f'Total Sub-areas: {total_subareas}'))
        self.stdout.write(self.style.SUCCESS('='*50))

