"""Read-only parking explorer and session views. Existing booking/exit APIs remain authoritative."""
import math
from flask import g, jsonify, request

RADII = (1000, 2500, 5000, 10000, 20000)
def distance_m(lat, lon, other_lat, other_lon):
    a = math.sin(math.radians(other_lat-lat)/2)**2 + math.cos(math.radians(lat))*math.cos(math.radians(other_lat))*math.sin(math.radians(other_lon-lon)/2)**2
    return round(12742000 * math.asin(math.sqrt(min(1,max(0,a)))))

def install_explorer_upgrade(app, db):
    @app.get("/api/explorer/inventory")
    def explorer_inventory():
        if not getattr(g, "user", None):
            return jsonify(error="Authentication required"), 401
        try:
            lat=float(request.args["lat"]); lon=float(request.args["lon"])
            radius=int(request.args.get("radius",2500))
            if not (6<=lat<=38 and 68<=lon<=98 and radius in RADII):
                raise ValueError()
        except (TypeError, ValueError, KeyError):
            return jsonify(error="Select a valid location and radius in India"),400
        dy=radius/110000; dx=radius/(110000*math.cos(math.radians(lat)))
        with db() as c:
            managed=c.execute("""SELECT l.id,l.name,l.address,l.osm_url,l.hourly_rate,
                s.id AS slot_id,s.vehicle_type,s.status,s.ev_zone
                FROM managed_locations l LEFT JOIN managed_slots s ON s.location_id=l.id
                WHERE l.active=1 ORDER BY l.name,s.id""").fetchall()
            # The existing Tamil Nadu catalog has coordinates and map identifiers.
            mapped=c.execute("""SELECT name,address,latitude,longitude,capacity,fee,access,
                parking_type,opening_hours,osm_url FROM mapped_parking_catalog
                WHERE latitude BETWEEN ? AND ? AND longitude BETWEEN ? AND ?""",
                (lat-dy,lat+dy,lon-dx,lon+dx)).fetchall()
            # Match only by identical canonical map source, never by a fuzzy name.
            geo=c.execute("""SELECT p.osm_url,p.latitude,p.longitude FROM mapped_parking_catalog p
                JOIN managed_locations l ON RTRIM(p.osm_url,'/')=RTRIM(l.osm_url,'/')
                WHERE l.active=1""").fetchall()
        coords={x["osm_url"].rstrip("/"): (x["latitude"],x["longitude"]) for x in geo}
        directory={}
        for r in managed:
            k=r["id"]
            if k not in directory:
                loc=dict(id=k,name=r["name"],address=r["address"],osm=r["osm_url"],hourly_rate=r["hourly_rate"],slots=[])
                pos=coords.get((r["osm_url"] or "").rstrip("/"))
                if pos:
                    loc.update(lat=pos[0],lon=pos[1],distance_m=distance_m(lat,lon,*pos))
                directory[k]=loc
            if r["slot_id"] is not None:
                directory[k]["slots"].append(dict(id=r["slot_id"],vehicle_type=r["vehicle_type"],status=r["status"],ev_zone=r["ev_zone"]))
        places=[]
        for r in mapped:
            d=distance_m(lat,lon,r["latitude"],r["longitude"])
            if d<=radius:
                places.append(dict(name=r["name"] or "Unnamed mapped parking",address=r["address"] or "Address not mapped",
                    lat=r["latitude"],lon=r["longitude"],distance_m=d,capacity=r["capacity"],fee=r["fee"],
                    access=r["access"],parking_type=r["parking_type"],opening_hours=r["opening_hours"],
                    osm=r["osm_url"],availability=None,source="catalog"))
        places.sort(key=lambda v:v["distance_m"])
        response=jsonify(mapped=places,managed=list(directory.values()))
        response.headers["Cache-Control"]="no-store"
        return response

    @app.get("/api/explorer/sessions")
    def explorer_sessions():
        if not getattr(g,"user",None):
            return jsonify(error="Authentication required"),401
        sql="""SELECT s.*,b.reference AS booking_reference,b.duration_hours AS booking_duration,
                b.status AS booking_status,ms.label AS slot_label,ms.floor AS slot_floor
                FROM sessions s
                LEFT JOIN local_bookings b ON b.id=s.booking_id AND b.user_id=s.user_id
                LEFT JOIN managed_slots ms ON ms.id=b.slot_id"""
        params=()
        if g.user["role"]!="admin":
            sql+=" WHERE s.user_id=?"; params=(g.user["id"],)
        sql+=" ORDER BY s.id DESC"
        with db() as c: rows=[dict(r) for r in c.execute(sql,params).fetchall()]
        response=jsonify(rows); response.headers["Cache-Control"]="no-store"; return response
