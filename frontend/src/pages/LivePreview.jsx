import React, { useEffect, useState } from "react";
import axios from "../utils/axios";

const LivePreview = () => {
  const [cameras, setCameras] = useState([]);

  useEffect(() => {
    const fetchCameras = async () => {
      try {
        const res = await axios.get("/streams/");
        setCameras(res.data.cameras);
      } catch (err) {
        console.error("Error fetching camera streams:", err);
      }
    };
    fetchCameras();
  }, []);

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-4 text-gray-800">Live Preview</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {cameras.map((camera) => (
          <div
            key={camera.id}
            className="rounded-lg shadow-md border border-gray-200 bg-white overflow-hidden"
          >
            <div className="p-4 border-b border-gray-100">
              <h2 className="text-lg font-semibold">{camera.name}</h2>
              <p className="text-sm text-gray-500">{camera.location}</p>
              <span
                className={`inline-block mt-1 px-2 py-1 text-xs rounded-full ${
                  camera.status === "Active"
                    ? "bg-green-100 text-green-700"
                    : "bg-gray-200 text-gray-600"
                }`}
              >
                {camera.status}
              </span>
            </div>

            <div className="aspect-video">
              <iframe
                src={camera.stream_url}
                width="100%"
                height="100%"
                allowFullScreen
                frameBorder="0"
                title={camera.name}
              ></iframe>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default LivePreview;
